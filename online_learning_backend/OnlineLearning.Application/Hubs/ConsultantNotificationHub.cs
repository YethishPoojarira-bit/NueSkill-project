using Microsoft.AspNetCore.SignalR;

namespace OnlineLearning.Application.Hubs
{
    public class ConsultantNotificationHub : Hub
    {
        public override async Task OnConnectedAsync()
        {
            var employeeId = Context.GetHttpContext()?.Request.Query["employeeId"];
            if (!string.IsNullOrEmpty(employeeId))
            {
                await Groups.AddToGroupAsync(Context.ConnectionId, employeeId);
            }
            await base.OnConnectedAsync();
        }
    }
}
