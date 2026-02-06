using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Dto.Review;


namespace OnlineLearning.Application.Interfaces
{
    public interface IReviewService
    {
        Task<ReviewQueueResponseDto> GetPendingSubmissionsForReviewer(Guid reviewerId, ReviewQueueRequestDto request);
        Task<ReviewDetailsDto> GetSubmissionDetails(Guid submissionId);
        Task SubmitAllReviews(ReviewSubmitDto dto, Guid reviewerId);
        Task<PracticeLeadDashboardDto> GetPracticeLeadDashboardData(Guid? skillId, int? days = null);
    }
}
