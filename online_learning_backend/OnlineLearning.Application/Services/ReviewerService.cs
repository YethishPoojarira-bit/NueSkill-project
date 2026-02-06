using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;

namespace OnlineLearning.Application.Services
{
    public class ReviewerService : IReviewerService
    {
        private readonly ApplicationDbContext _context;
        private readonly ISmeNotificationService _notificationService;

        public ReviewerService(ApplicationDbContext context, ISmeNotificationService notificationService)
        {
            _context = context;
            _notificationService = notificationService;
        }

        public async Task<IEnumerable<ReviewerDto>> GetReviewersAsync()
        {
            var reviewers = await _context.AssignmentReviewers
                .AsNoTracking()
                .Include(r => r.Reviewer)
                .Include(r => r.Skill)
                .Include(r => r.AssignedSubmissions)
                .ToListAsync();

            return reviewers
                .Select(r => new ReviewerDto
                {
                    ReviewerId = r.AssignmentReviewerId,
                    Name = r.Reviewer != null ? r.Reviewer.Name : "Unknown",
                    Skill = r.Skill != null ? r.Skill.Name : "Unassigned",
                    AssignedCount = r.AssignedSubmissions != null ? r.AssignedSubmissions.Count : 0
                })
                .OrderBy(r => r.Name)
                .ToList();
        }

        public async Task<Guid> CreateReviewerAsync(CreateReviewerDto dto)
        {
            if (dto == null)
                throw new ArgumentException("Reviewer details are required.");

            var employee = await _context.Employees
                .FirstOrDefaultAsync(e => e.Email == dto.Email);

            if (employee == null)
                throw new KeyNotFoundException("Employee not found.");

            var skill = await _context.Skills
                .FirstOrDefaultAsync(s => s.SkillId == dto.SkillId);

            if (skill == null)
                throw new KeyNotFoundException("Skill not found.");

            var alreadyExists = await _context.AssignmentReviewers
                .AnyAsync(r => r.ReviewerId == employee.EmployeeId);

            if (alreadyExists)
                throw new InvalidOperationException("Reviewer already exists.");

            var reviewer = new AssignmentReviewer
            {
                AssignmentReviewerId = Guid.NewGuid(),
                ReviewerId = employee.EmployeeId,
                SkillId = dto.SkillId,
                CreatedAt = DateTime.UtcNow
            };

            _context.AssignmentReviewers.Add(reviewer);
            await _context.SaveChangesAsync();

            return reviewer.AssignmentReviewerId;
        }

        public async Task<ReviewerNotificationDto> AssignReviewerAsync(AssignReviewerDto dto)
        {
            if (dto.SubmissionId == Guid.Empty || dto.ReviewerId == Guid.Empty)
                throw new ArgumentException("Invalid submission or reviewer ID.");


            var submission = await _context.AssignmentSubmissions
                .Include(s => s.Assignment)
                .Include(s => s.Assignment)
                .FirstOrDefaultAsync(s => s.SubmissionId == dto.SubmissionId);

            if (submission == null)
                throw new KeyNotFoundException("Submission not found.");


            var assignmentReviewer = await _context.AssignmentReviewers
                .Include(r => r.Reviewer)
                .FirstOrDefaultAsync(r => r.AssignmentReviewerId == dto.ReviewerId);

            if (assignmentReviewer == null || assignmentReviewer.Reviewer == null)
                throw new KeyNotFoundException("Reviewer not found.");

            if (assignmentReviewer.Reviewer == null)
                throw new KeyNotFoundException("Reviewer details missing.");

            var alreadyAssigned = await _context.AssignedSubmissions
                .AnyAsync(a => a.SubmissionId == dto.SubmissionId);

            if (alreadyAssigned)
                throw new InvalidOperationException("Submission already assigned to a reviewer.");

            var assigned = new AssignedSubmission
            {
                AssignedSubmissionId = Guid.NewGuid(),
                SubmissionId = dto.SubmissionId,
                AssignmentReviewerId = dto.ReviewerId,
            };

            _context.AssignedSubmissions.Add(assigned);



            _context.AssignmentSubmissions.Update(submission);
            await _context.SaveChangesAsync();

            var assignmentName = submission.Assignment?.Title ?? "Untitled Assignment";
            var message = $"You’ve been assigned a new submission to review: {assignmentName}.";

            var employeeId = assignmentReviewer.Reviewer.EmployeeId;


            var notification = await _notificationService.SendNotificationAsync(
                employeeId,
                message,
                dto.SubmissionId,
                "AssignmentSubmitted"
            );


            return new ReviewerNotificationDto
            {
                NotificationId = notification.NotificationId,
                EmployeeId = notification.EmployeeId,
                Message = notification.Message,
                Type = notification.Type,
                CreatedAt = notification.CreatedAt,
                SubmissionId = notification.SubmissionId
            };
        }
        public async Task<bool> UpdateReviewerAsync(Guid id, UpdateReviewerDto dto)
        {
            if (dto.SubmissionId == Guid.Empty || dto.ReviewerId == Guid.Empty)
                throw new ArgumentException("Invalid SubmissionId or ReviewerId.");

            var assignedSubmission = await _context.AssignedSubmissions
                .Include(a => a.AssignmentReviewer)
                .ThenInclude(r => r.Reviewer)
                .FirstOrDefaultAsync(a => a.SubmissionId == dto.SubmissionId);

            if (assignedSubmission == null)
                throw new KeyNotFoundException("Assigned submission not found.");

            var newReviewer = await _context.AssignmentReviewers
                .Include(r => r.Reviewer)
                .FirstOrDefaultAsync(r => r.AssignmentReviewerId == dto.ReviewerId);

            if (newReviewer == null)
                throw new KeyNotFoundException("Reviewer not found.");

            if (assignedSubmission.AssignmentReviewerId == dto.ReviewerId)
                throw new InvalidOperationException("Reviewer is already assigned to this submission.");

            assignedSubmission.AssignmentReviewerId = dto.ReviewerId;
            await _context.SaveChangesAsync();

            var submission = await _context.AssignmentSubmissions
                .Include(s => s.Assignment)
                .FirstOrDefaultAsync(s => s.SubmissionId == dto.SubmissionId);

            if (submission != null && newReviewer.Reviewer != null)
            {
                var title = submission.Assignment != null ? submission.Assignment.Title : "Untitled";
                var message = $"You’ve been reassigned a submission to review: {title}.";

                await _notificationService.SendNotificationAsync(
                    newReviewer.Reviewer.EmployeeId,
                    message,
                    dto.SubmissionId,
                    "Reassignment"
                );
            }

            return true;
        }

        public async Task<IEnumerable<ReviewerOverviewDto>> GetReviewerOverviewAsync()
        {
            var submissions = await _context.AssignmentSubmissions
                .AsNoTracking()
                .Include(s => s.Assignment)
                .Include(s => s.SubmittedByNavigation)
                .Include(s => s.AssignedSubmissions)
                    .ThenInclude(a => a.AssignmentReviewer)
                    .ThenInclude(r => r.Reviewer)
                .Where(s => s.Status == "ReadyForReview" || s.Status == "InReview")
                .ToListAsync();

            var overview = submissions.Select(s =>
            {
                var reviewerNames = s.AssignedSubmissions != null && s.AssignedSubmissions.Any()
                    ? string.Join(", ", s.AssignedSubmissions
                        .Where(a => a.AssignmentReviewer != null && a.AssignmentReviewer.Reviewer != null)
                        .Select(a => a.AssignmentReviewer.Reviewer.Name ?? "Unassigned"))
                    : "Unassigned";

                var consultantName = s.SubmittedByNavigation != null ? s.SubmittedByNavigation.Name : "Unknown";
                var title = s.Assignment != null ? s.Assignment.Title : "Untitled";
                var type = s.Assignment != null ? s.Assignment.Type : "N/A";
                var status = (s.AssignedSubmissions != null && s.AssignedSubmissions.Any()) ? "Assigned" : "Pending";

                return new ReviewerOverviewDto
                {
                    SubmissionId = s.SubmissionId,
                    ConsultantName = consultantName,
                    AssignmentTitle = title,
                    Type = type,
                    DateSubmitted = s.SubmittedAt,
                    Reviewer = reviewerNames,
                    Status = status
                };
            })
            .OrderByDescending(s => s.DateSubmitted)
            .ToList();

            return overview;
        }

        public async Task<DashboardStatsDto> GetReviewerDashboardStatsAsync()
        {
            var totalSubmissions = await _context.AssignmentSubmissions.CountAsync();
            var readyForReview = await _context.AssignmentSubmissions.CountAsync(s => s.Status == "ReadyForReview");
            var inReview = await _context.AssignmentSubmissions.CountAsync(s => s.Status == "InReview");
            var completed = await _context.AssignmentSubmissions.CountAsync(s => s.Status == "Completed");

            return new DashboardStatsDto
            {
                TotalSubmissions = totalSubmissions,
                ReadyForReview = readyForReview,
                InReview = inReview,
                Completed = completed
            };
        }
    }
}
