using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Dto.GradingSummary;
using OnlineLearning.Infrastructure.Persistence;
using OnlineLearning.Domain.Enums;

namespace OnlineLearning.Application.Services
{
    public class GradeSummaryService : IGradeSummaryService
    {
        private readonly ApplicationDbContext _context;

        public GradeSummaryService(ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<GradingSummaryReviewDto> GetGradingSummaryAsync(Guid submissionId, Guid employeeId)
        {
            var reviewedStatus = SubmissionStatus.Reviewed.ToString();

            var submission = await _context.AssignmentSubmissions
                .Include(s => s.Assignment)
                .Include(s => s.SubmittedByNavigation)
                .FirstOrDefaultAsync(s =>
                    s.SubmissionId == submissionId &&
                    s.Status == reviewedStatus &&
                    s.SubmittedBy.HasValue &&
                    s.SubmittedBy.Value == employeeId
                );

            if (submission == null)
                throw new Exception("No grading summary found for this submission or employee.");

            var responses = await _context.Responses
                .Include(r => r.Question)
                    .ThenInclude(q => q.Option)
                .Include(r => r.ResponseReviews)
                .Where(r => r.SubmissionId == submissionId)
                .ToListAsync();

            if (!responses.Any())
                throw new Exception("No responses found for this submission.");

            var questionReviews = new List<GradingQuestionReviewDto>();

            foreach (var response in responses)
            {
                var latestReview = response.ResponseReviews
                    .OrderByDescending(rr => rr.ReviewedAt)
                    .FirstOrDefault();

                if (latestReview == null) continue;

                var options = response.Question.Option
                    .Select(o => new OptionDto
                    {
                        OptionId = o.OptionId,
                        OptionText = o.OptionText ?? string.Empty,
                        IsCorrect = o.IsCorrect ?? false,
                        IsSelected = string.Equals(o.OptionText?.Trim(), response.ResponseText?.Trim(), StringComparison.OrdinalIgnoreCase)
                    }).ToList();

                var correctOption = options.FirstOrDefault(o => o.IsCorrect);

                bool? isCorrect = null;
                if (string.Equals(response.Question.QuestionType, "MCQ", StringComparison.OrdinalIgnoreCase))
                {
                    isCorrect = options.Any(o => o.IsCorrect && o.IsSelected);
                }

               
                decimal maxScore = 0;
                if (response.Question != null)
                {
                    maxScore = response.Question.MaxScore ?? 0;
                }

                questionReviews.Add(new GradingQuestionReviewDto
                {
                    QuestionId = (Guid)response.QuestionId,
                    QuestionText = response.Question?.QuestionText ?? "Unknown Question",
                    QuestionType = response.Question?.QuestionType ?? "Unknown",
                    Options = options,
                    SelectedAnswer = response.ResponseText,
                    CorrectOptionId = correctOption?.OptionId,
                    IsCorrect = isCorrect,
                    MarksObtained = latestReview?.Score,
                    Feedback = latestReview?.Feedback,
                    MaxScore = maxScore 
                });
            }

            return new GradingSummaryReviewDto
            {
                SubmissionId = submission.SubmissionId,
                EmployeeId = submission.SubmittedBy ?? Guid.Empty,
                EmployeeName = submission.SubmittedByNavigation?.Name ?? "Unknown",
                AssignmentTitle = submission.Assignment?.Title ?? "Untitled",
                QuestionReviews = questionReviews
            };
        }
    }
}
