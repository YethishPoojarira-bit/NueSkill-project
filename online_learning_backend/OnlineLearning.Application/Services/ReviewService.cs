using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Dto.Review;
using OnlineLearning.Domain.Enums;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;
using System.ComponentModel.DataAnnotations;

namespace OnlineLearning.Application.Services
{
    public class ReviewService : IReviewService
    {
        private readonly ApplicationDbContext _context;
        private readonly IConsultantNotificationService _notificationService;

        public ReviewService(ApplicationDbContext context, IConsultantNotificationService notificationService)
        {
            _context = context;
            _notificationService = notificationService;
        }

        public async Task<ReviewQueueResponseDto> GetPendingSubmissionsForReviewer(Guid reviewerId, ReviewQueueRequestDto request)
        {
            var assignmentReviewerIds = await _context.AssignmentReviewers
                .Where(r => r.ReviewerId == reviewerId)
                .Select(r => r.AssignmentReviewerId)
                .ToListAsync();

            if (!assignmentReviewerIds.Any())
            {
                return new ReviewQueueResponseDto
                {
                    Data = new List<ReviewQueueDto>(),
                    TotalCount = 0,
                    TotalPages = 0,
                    CurrentPage = request.Page
                };
            }

            var assignedSubmissions = await _context.AssignedSubmissions
                .Where(a => assignmentReviewerIds.Contains(a.AssignmentReviewerId))
                .Select(a => a.SubmissionId)
                .ToListAsync();

            if (!assignedSubmissions.Any())
            {
                return new ReviewQueueResponseDto
                {
                    Data = new List<ReviewQueueDto>(),
                    TotalCount = 0,
                    TotalPages = 0,
                    CurrentPage = request.Page
                };
            }

            var query = _context.AssignmentSubmissions
                .Include(s => s.Assignment)
                    .ThenInclude(a => a.Skill)
                        .ThenInclude(sk => sk.Practice)
                .Include(s => s.SubmittedByNavigation)
                .Where(s => assignedSubmissions.Contains(s.SubmissionId))
                .AsQueryable();

            if (!string.IsNullOrWhiteSpace(request.Search))
            {
                var searchLower = request.Search.ToLower();
                query = query.Where(s =>
                    s.SubmittedByNavigation.Name.ToLower().Contains(searchLower) ||
                    s.Assignment.Title.ToLower().Contains(searchLower));
            }

            if (request.PracticeId.HasValue && request.PracticeId != Guid.Empty)
            {
                query = query.Where(s => s.Assignment.Skill.PracticeId == request.PracticeId);
            }

            if (request.SkillId.HasValue && request.SkillId != Guid.Empty)
            {
                query = query.Where(s => s.Assignment.SkillId == request.SkillId);
            }

            if (request.Status.HasValue)
            {
                var statusEnumName = ((SubmissionStatus)request.Status.Value).ToString();
                query = query.Where(s => s.Status == statusEnumName);
            }

            var totalCount = await query.CountAsync();

            var totalPages = (int)Math.Ceiling(totalCount / (double)request.Limit);

            var submissions = await query
                .OrderByDescending(s => s.SubmittedAt)
                .Skip((request.Page - 1) * request.Limit)
                .Take(request.Limit)
                .Select(s => new ReviewQueueDto
                {
                    SubmissionId = s.SubmissionId,
                    CandidateName = s.SubmittedByNavigation.Name,
                    AssignmentTitle = s.Assignment.Title,
                    SubmittedAt = (DateTime)s.SubmittedAt,
                    Status = GetSubmissionEnumValue(s.Status),
                    SubmittedBy = s.SubmittedBy
                })
                .ToListAsync();

            return new ReviewQueueResponseDto
            {
                Data = submissions,
                TotalCount = totalCount,
                TotalPages = totalPages,
                CurrentPage = request.Page
            };
        }

        public async Task<ReviewDetailsDto> GetSubmissionDetails(Guid submissionId)
        {
            var submission = await _context.AssignmentSubmissions
                .Include(s => s.Assignment)
                .Include(s => s.SubmittedByNavigation)
                .FirstOrDefaultAsync(s => s.SubmissionId == submissionId);

            if (submission == null)
                throw new Exception("Submission not found.");

            var responses = await _context.Responses
                .Include(r => r.Question)
                .Where(r => r.SubmissionId == submissionId)
                .ToListAsync();

            var questions = new List<QuestionResponseDto>();

            foreach (var response in responses)
            {
                List<OptionResponseDto>? options = null;

                if (response.Question.QuestionType.Equals("MCQ", StringComparison.OrdinalIgnoreCase))
                {
                    options = await _context.Options
                        .Where(o => o.QuestionId == response.QuestionId)
                        .Select(o => new OptionResponseDto
                        {
                            OptionText = o.OptionText,
                            IsCorrect = (bool)o.IsCorrect,
                            IsSelected = (!string.IsNullOrEmpty(response.ResponseText) &&
                                          response.ResponseText.Trim().ToLower() == o.OptionText.Trim().ToLower())
                        })
                        .ToListAsync();
                }

                questions.Add(new QuestionResponseDto
                {
                    QuestionId = (Guid)response.QuestionId,
                    QuestionText = response.Question.QuestionText,
                    QuestionType = response.Question.QuestionType,
                    ResponseText = response.ResponseText,
                    GitHubURL = response.GitHubUrl,
                    Options = options,
                    MaxScore = response.Question.MaxScore
                });
            }

            return new ReviewDetailsDto
            {
                AssignmentTitle = submission.Assignment.Title,
                CandidateName = submission.SubmittedByNavigation.Name,
                Questions = questions
            };
        }

        public async Task SubmitAllReviews(ReviewSubmitDto dto, Guid reviewerId)
        {
            var submission = await _context.AssignmentSubmissions
                .Include(s => s.Assignment)
                .Include(s => s.SubmittedByNavigation)
                .FirstOrDefaultAsync(s => s.SubmissionId == dto.SubmissionId);

            if (submission == null)
                throw new Exception("Submission not found.");

            foreach (var review in dto.Reviews)
            {
                var response = await _context.Responses
                    .FirstOrDefaultAsync(r =>
                        r.SubmissionId == dto.SubmissionId &&
                        r.QuestionId == review.QuestionId);

                if (response == null)
                    continue;

                var existingReview = await _context.ResponseReviews
                    .FirstOrDefaultAsync(rr =>
                        rr.ResponseId == response.ResponseId &&
                        rr.ReviewerId == reviewerId);

                if (existingReview != null)
                {
                    existingReview.Score = review.Score ?? existingReview.Score;
                    existingReview.Feedback = review.Feedback ?? existingReview.Feedback;
                    existingReview.UpdatedAt = DateTime.UtcNow;
                    existingReview.UpdatedBy = reviewerId;
                }
                else
                {
                    var responseReview = new ResponseReview
                    {
                        ResponseReviewId = Guid.NewGuid(),
                        ResponseId = response.ResponseId,
                        ReviewerId = reviewerId,
                        Score = review.Score ?? 0,
                        Feedback = review.Feedback ?? "",
                        ReviewedAt = DateTime.UtcNow,
                        CreatedAt = DateTime.UtcNow,
                        CreatedBy = reviewerId,
                        UpdatedAt = DateTime.UtcNow,
                        UpdatedBy = reviewerId
                    };
                    _context.ResponseReviews.Add(responseReview);
                }
            }

            switch (dto.Status)
            {
                case SubmissionStatus.InReview:
                    submission.Status = GetSubmissionStatusText(SubmissionStatus.InReview);
                    break;
                case SubmissionStatus.Reviewed:
                    submission.Status = GetSubmissionStatusText(SubmissionStatus.Reviewed);
                    break;
                default:
                    submission.Status = GetSubmissionStatusText(SubmissionStatus.ReadyforReview);
                    break;
            }

            await _context.SaveChangesAsync();
            var consultant = submission.SubmittedByNavigation;
            if (consultant != null)
            {
                var message = $"Your submission for '{submission.Assignment.Title}' has been reviewed.";
                await _notificationService.SendNotificationToUser(
                    consultant.EmployeeId,
                    message,
                    submission.SubmissionId
                );
            }

        }

        public static SubmissionStatus GetSubmissionEnumValue(string? status)
        {
            if (string.IsNullOrWhiteSpace(status))
                return SubmissionStatus.ReadyforReview;

            if (Enum.TryParse(status.Replace(" ", ""), true, out SubmissionStatus value))
                return value;

            foreach (SubmissionStatus enumValue in Enum.GetValues(typeof(SubmissionStatus)))
            {
                var displayAttr = enumValue
                    .GetType()
                    .GetField(enumValue.ToString())
                    ?.GetCustomAttributes(typeof(DisplayAttribute), false)
                    .FirstOrDefault() as DisplayAttribute;

                if (displayAttr?.Name?.Equals(status, StringComparison.OrdinalIgnoreCase) == true)
                    return enumValue;
            }

            return SubmissionStatus.ReadyforReview;
        }

        public static string GetSubmissionStatusText(Enum enumValue)
        {
            var field = enumValue.GetType().GetField(enumValue.ToString());
            var attribute = (DisplayAttribute?)Attribute.GetCustomAttribute(field, typeof(DisplayAttribute));
            return attribute?.Name ?? enumValue.ToString();
        }

        public async Task<PracticeLeadDashboardDto> GetPracticeLeadDashboardData(Guid? skillId, int? days = null)
        {
            var assignmentsQuery = _context.Assignments.AsQueryable();

            if (skillId.HasValue && skillId != Guid.Empty)
                assignmentsQuery = assignmentsQuery.Where(a => a.SkillId == skillId);

            if (days.HasValue && days.Value > 0)
            {
                var startDate = DateTime.UtcNow.AddDays(-days.Value);
                assignmentsQuery = assignmentsQuery.Where(a => a.CreatedAt >= startDate);
            }

            var totalAssignments = await assignmentsQuery.CountAsync();

            if (totalAssignments == 0)
            {
                return new PracticeLeadDashboardDto
                {
                    TotalAssignments = 0,
                    ReviewedPercentage = 0,
                    TotalSkills = 0,
                    StatusData = new List<StatusCountDto>
            {
                new() { Status = "Ready to Review", Count = 0 },
                new() { Status = "In Review", Count = 0 },
                new() { Status = "Reviewed", Count = 0 }
            }
                };
            }

            var assignmentIds = await assignmentsQuery
                .Select(a => a.AssignmentId)
                .ToListAsync();

            var submissionList = await _context.AssignmentSubmissions
                .Where(s => s.AssignmentId.HasValue && assignmentIds.Contains(s.AssignmentId.Value))
                .Select(s => new { s.AssignmentId, s.Status })
                .ToListAsync();

           
            string Normalize(string s) => (s ?? string.Empty)
                .Replace(" ", string.Empty)
                .Replace("_", string.Empty)
                .Trim()
                .ToLowerInvariant();

            var assignmentStatusMap = submissionList
                .GroupBy(x => x.AssignmentId)
                .ToDictionary(
                    g => g.Key,
                    g =>
                    {
                        var statuses = g.Select(x => Normalize(x.Status)).ToList();

                        if (statuses.Any(s =>
                                s == "reviewed" ||
                                s == "completed" ||
                                s == "approved"))
                        {
                            return "Reviewed";
                        }

                        if (statuses.Any(s =>
                                s == "inreview" ||
                                s == "underreview" ||
                                s == "assigned"))
                        {
                            return "In Review";
                        }

                        if (statuses.Any(s =>
                                s == "readytoreview" ||
                                s == "readyforreview" ||
                                s == "pendingreview" ||
                                s == "pending" ||
                                s == "submitted"))
                        {
                            return "Ready to Review";
                        }

                        return "Unknown";
                    });

            int reviewedCount = assignmentStatusMap.Count(kv => kv.Value == "Reviewed");
            int inReviewCount = assignmentStatusMap.Count(kv => kv.Value == "In Review");
            int readyCount = assignmentStatusMap.Count(kv => kv.Value == "Ready to Review");

            double reviewedPercentage = totalAssignments == 0
                ? 0
                : Math.Min(100, (double)reviewedCount / totalAssignments * 100);

            int totalSkills = (skillId.HasValue && skillId != Guid.Empty)
                ? 1
                : await _context.Assignments.Select(a => a.SkillId).Distinct().CountAsync();

            return new PracticeLeadDashboardDto
            {
                TotalAssignments = totalAssignments,
                ReviewedPercentage = Math.Round(reviewedPercentage, 1),
                TotalSkills = totalSkills,
                StatusData = new List<StatusCountDto>
        {
            new() { Status = "Ready to Review", Count = readyCount },
            new() { Status = "In Review", Count = inReviewCount },
            new() { Status = "Reviewed", Count = reviewedCount }
        }
            };
        }
    }
}
