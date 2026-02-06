using System;
using System.Threading.Tasks;

namespace OnlineLearning.Application.Interfaces
{
    public interface IConsultantNotificationService
    {
        Task SendNotificationToUser(Guid employeeId, string message, Guid? submissionId);
    }
}
