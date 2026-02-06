using Microsoft.AspNetCore.SignalR;
using OnlineLearning.Application.Hubs;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;
using System;
using System.Threading.Tasks;

namespace OnlineLearning.Application.Services
{
    public class ConsultantNotificationService : IConsultantNotificationService
    {
        private readonly ApplicationDbContext _context;
        private readonly IHubContext<ConsultantNotificationHub> _hubContext;

        public ConsultantNotificationService(ApplicationDbContext context, IHubContext<ConsultantNotificationHub> hubContext)
        {
            _context = context;
            _hubContext = hubContext;
        }

        public async Task SendNotificationToUser(Guid employeeId, string message, Guid? submissionId)
        {
            var notification = new Notification
            {
                NotificationId = Guid.NewGuid(),
                EmployeeId = employeeId,
                Message = message,
                SubmissionId = submissionId,
                CreatedAt = DateTime.Now,
                CreatedBy = employeeId,     
            };

            _context.Notifications.Add(notification);
            await _context.SaveChangesAsync();

            await _hubContext.Clients.Group(employeeId.ToString())
                .SendAsync("ReceiveNotification", new
                {
                    message,
                    submissionId,
                    createdAt = notification.CreatedAt,
                });
        }
    }
}
