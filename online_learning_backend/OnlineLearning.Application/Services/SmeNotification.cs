using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Microsoft.AspNetCore.SignalR;
using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Hubs;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;

namespace OnlineLearning.Application.Services
{
    public class SmeNotificationService : ISmeNotificationService
    {
        private readonly ApplicationDbContext _context;
        private readonly IHubContext<SmeNotificationHub> _smeHubContext;

        public SmeNotificationService(
            ApplicationDbContext context,
            IHubContext<SmeNotificationHub> smeHubContext)
        {
            _context = context;
            _smeHubContext = smeHubContext;
        }

       
        public async Task<Notification> SendNotificationAsync(Guid reviewerId, string message, Guid submissionId, string type)
        {
            if (reviewerId == Guid.Empty)
            {
                throw new ArgumentException("ReviewerId cannot be empty.");
            }

            var notification = new Notification
            {
                NotificationId = Guid.NewGuid(),
                EmployeeId = reviewerId,  
                Message = message,
                Type = type,
                SubmissionId = submissionId,
                CreatedAt = DateTime.UtcNow,
                CreatedBy = Guid.Empty
            };

            try
            {
             
                _context.Notifications.Add(notification);
                await _context.SaveChangesAsync();

               
                await SmeNotificationHub.SendNotificationToSme(notification);

            }
            catch (Exception ex)
            {
                throw;
            }

            return notification;
        }

      
        public async Task<IEnumerable<ReviewerNotificationDto>> GetLatestNotificationsAsync(Guid employeeId, int count = 5)
        {
            try
            {
                return await _context.Notifications
                    .Where(n => n.EmployeeId == employeeId)
                    .OrderByDescending(n => n.CreatedAt)
                    .Take(count)
                    .Select(n => new ReviewerNotificationDto
                    {
                        NotificationId = n.NotificationId,
                        EmployeeId = n.EmployeeId,
                        Message = n.Message,
                        Type = n.Type,
                        CreatedAt = n.CreatedAt,
                        SubmissionId = n.SubmissionId
                    })
                    .ToListAsync();
            }
            catch (Exception ex)
            {
               
                throw;
            }
        }
    }
}
