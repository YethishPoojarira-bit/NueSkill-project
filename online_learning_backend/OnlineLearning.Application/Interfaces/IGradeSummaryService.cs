
using OnlineLearning.Domain.Dto;

namespace OnlineLearning.Application.Interfaces
{
    public interface IGradeSummaryService
    {

        Task<GradingSummaryReviewDto> GetGradingSummaryAsync(Guid submissionId, Guid employeeId);
    }
}
