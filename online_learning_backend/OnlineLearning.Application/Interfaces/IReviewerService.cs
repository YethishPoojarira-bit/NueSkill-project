using OnlineLearning.Domain.Dto;
using System;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace OnlineLearning.Application.Interfaces
{
    public interface IReviewerService
    {
        Task<IEnumerable<ReviewerDto>> GetReviewersAsync();

        Task<Guid> CreateReviewerAsync(CreateReviewerDto dto);

        Task<bool> UpdateReviewerAsync(Guid id, UpdateReviewerDto dto);

        Task<ReviewerNotificationDto> AssignReviewerAsync(AssignReviewerDto dto);

        Task<IEnumerable<ReviewerOverviewDto>> GetReviewerOverviewAsync();

        Task<DashboardStatsDto> GetReviewerDashboardStatsAsync();
       
    }
}