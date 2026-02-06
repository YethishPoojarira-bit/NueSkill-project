using Microsoft.AspNetCore.SignalR;
using System;
using System.Collections.Concurrent;
using System.Linq;
using System.Threading.Tasks;
using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.Application.Hubs
{
    public class SmeNotificationHub : Hub
    {
        
        private static readonly ConcurrentDictionary<Guid, string> ConnectedSmes = new();

       
        private static IHubContext<SmeNotificationHub>? _hubContext;

     
        public static void ConfigureHubContext(IHubContext<SmeNotificationHub> hubContext)
        {
            _hubContext = hubContext;
        }

        public override async Task OnConnectedAsync()
        {
            var httpContext = Context.GetHttpContext();
            var employeeIdString = httpContext?.Request.Query["employeeId"].ToString();

            if (Guid.TryParse(employeeIdString, out var smeId))
            {
                ConnectedSmes[smeId] = Context.ConnectionId;
              
            }
            

            await base.OnConnectedAsync();
        }

        public override async Task OnDisconnectedAsync(Exception? exception)
        {
            var disconnected = ConnectedSmes.FirstOrDefault(x => x.Value == Context.ConnectionId);
            if (disconnected.Key != Guid.Empty)
            {
                ConnectedSmes.TryRemove(disconnected.Key, out _);
            }

            await base.OnDisconnectedAsync(exception);
        }

      
        public static async Task SendNotificationToSme(Notification notification)
        {
            
            if (ConnectedSmes.TryGetValue(notification.EmployeeId, out var connectionId))
            {
                
                await _hubContext.Clients.Client(connectionId)
                    .SendAsync("ReceiveSmeNotification", new
                    {
                        notification.NotificationId,
                        notification.EmployeeId,
                        notification.Message,
                        notification.Type,
                        notification.SubmissionId,
                        notification.CreatedAt
                    });
            }
           
        }
    }
}
