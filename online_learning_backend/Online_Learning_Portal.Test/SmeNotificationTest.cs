using Microsoft.AspNetCore.SignalR;
using Microsoft.EntityFrameworkCore;
using Moq;
using NUnit.Framework;
using OnlineLearning.Application.Hubs;
using OnlineLearning.Application.Services;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;


namespace Online_Learning_Portal.Test
{
    [TestFixture]
    public class SmeNotificationServiceTests
    {
        private Mock<ApplicationDbContext> _mockContext;
        private Mock<DbSet<Notification>> _mockSet;
        private Mock<IHubContext<SmeNotificationHub>> _mockHubContext;
        private Mock<IClientProxy> _mockClientProxy;
        private SmeNotificationService _service;

        [SetUp]
        public void Setup()
        {
            var employeeId = Guid.NewGuid();
            var submissionId = Guid.NewGuid();

            var data = new List<Notification>
            {
                new Notification
                {
                    NotificationId = Guid.NewGuid(),
                    EmployeeId = employeeId,
                    Message = "You have been assigned a submission",
                    Type = "NewAssignment",
                    SubmissionId = submissionId,
                    CreatedAt = DateTime.UtcNow
                }
            }.AsQueryable();

            _mockSet = new Mock<DbSet<Notification>>();
            _mockSet.As<IQueryable<Notification>>().Setup(m => m.Provider).Returns(data.Provider);
            _mockSet.As<IQueryable<Notification>>().Setup(m => m.Expression).Returns(data.Expression);
            _mockSet.As<IQueryable<Notification>>().Setup(m => m.ElementType).Returns(data.ElementType);
            _mockSet.As<IQueryable<Notification>>().Setup(m => m.GetEnumerator()).Returns(data.GetEnumerator());

           
            _mockContext = new Mock<ApplicationDbContext>();
            _mockContext.Setup(c => c.Notifications).Returns(_mockSet.Object);

          
            _mockClientProxy = new Mock<IClientProxy>();
            var mockClients = new Mock<IHubClients>();
            mockClients.Setup(c => c.User(It.IsAny<string>())).Returns(_mockClientProxy.Object);

            _mockHubContext = new Mock<IHubContext<SmeNotificationHub>>();
            _mockHubContext.SetupGet(x => x.Clients).Returns(mockClients.Object);

            _service = new SmeNotificationService(_mockContext.Object, _mockHubContext.Object);
        }

        [Test]
        public async Task SendNotificationAsync_Should_Save_And_Send_To_User()
        {
            
            var employeeId = Guid.NewGuid();
            var submissionId = Guid.NewGuid();
            var message = "You have a new submission";
            var type = "NewAssignment";

            object[]? sentArgs = null;
            _mockClientProxy
                .Setup(c => c.SendCoreAsync("ReceiveNotification", It.IsAny<object[]>(), default))
                .Callback<string, object[], CancellationToken>((_, args, __) => sentArgs = args)
                .Returns(Task.CompletedTask);

        
            var result = await _service.SendNotificationAsync(employeeId, message, submissionId, type);

            _mockContext.Verify(c => c.Notifications.Add(It.IsAny<Notification>()), Times.Once);
            _mockContext.Verify(c => c.SaveChangesAsync(It.IsAny<CancellationToken>()), Times.Once);
            _mockHubContext.Verify(h => h.Clients.User(employeeId.ToString()), Times.Once);
            _mockClientProxy.Verify(c => c.SendCoreAsync("ReceiveNotification", It.IsAny<object[]>(), default), Times.Once);

            Assert.That(result.Message, Is.EqualTo(message));
            Assert.That(result.SubmissionId, Is.EqualTo(submissionId));

        
            Assert.NotNull(sentArgs);
            var sentObj = sentArgs![0];
            var sentMessage = sentObj.GetType().GetProperty("Message")?.GetValue(sentObj)?.ToString();
            Assert.That(sentMessage, Is.EqualTo(message));
        }

        [Test]
        public async Task GetLatestNotificationsAsync_Should_Return_Mapped_Dtos()
        {
          
            var employeeId = _mockContext.Object.Notifications.First().EmployeeId;

        
            var result = await _service.GetLatestNotificationsAsync(employeeId);

    
            Assert.NotNull(result);
            var list = result.ToList();
            Assert.That(list.Count, Is.EqualTo(1));
            Assert.That(list[0], Is.TypeOf<ReviewerNotificationDto>());
            Assert.That(list[0].Message, Does.Contain("assigned"));
        }
    }
}
