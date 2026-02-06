using System;
using System.Threading.Tasks;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.Application.Interfaces
{
    public interface ISmeNotificationService
    {
        Task<Notification> SendNotificationAsync(Guid employeeId, string message, Guid submissionId, string type);
        Task<IEnumerable<ReviewerNotificationDto>> GetLatestNotificationsAsync(Guid employeeId, int count = 5);
    }
}

