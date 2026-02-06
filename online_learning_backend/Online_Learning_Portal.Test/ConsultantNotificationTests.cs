using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Moq;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;

namespace Online_Learning_Portal.Test
{
    [TestFixture]
    public class ConsultantNotificationControllerTests
    {
        private ConsultantNotificationController _controller;
        private Mock<ApplicationDbContext> _mockContext;
        private Mock<DbSet<Notification>> _mockNotificationSet;
        private Mock<DbSet<Employee>> _mockEmployeeSet;
        [SetUp]
        public void Setup()
        {
            var notifications = new List<Notification>().AsQueryable();
            var employees = new List<Employee>().AsQueryable();

            _mockNotificationSet = CreateMockDbSet(notifications);
            _mockEmployeeSet = CreateMockDbSet(employees);
            _mockContext = new Mock<ApplicationDbContext>();
            _mockContext.Setup(c => c.Notifications).Returns(_mockNotificationSet.Object);
            _mockContext.Setup(c => c.Employees).Returns(_mockEmployeeSet.Object);
            _controller = new ConsultantNotificationController(_mockContext.Object);
        }
        [Test]
        public void GetNotifications_Returns_BadRequest_When_EmployeeId_Empty()
        {
            var result = _controller.GetNotifications(Guid.Empty);
            Assert.That(result, Is.TypeOf<BadRequestObjectResult>());
        }
        [Test]
        public void GetNotifications_Returns_NotFound_When_Employee_Not_Exists()
        {
            var result = _controller.GetNotifications(Guid.NewGuid());
            Assert.That(result, Is.TypeOf<NotFoundObjectResult>());
            Assert.That((result as NotFoundObjectResult)?.Value, Is.EqualTo("Employee not found."));
        }
        [Test]
        public void GetNotifications_Returns_Ok_When_Notifications_Exist()
        {
            var employeeId = Guid.NewGuid();
            var employeeData = new List<Employee>
            {
                new Employee { EmployeeId = employeeId, Name = "Ravi" }
            }.AsQueryable();
            _mockEmployeeSet = CreateMockDbSet(employeeData);
            _mockContext.Setup(c => c.Employees).Returns(_mockEmployeeSet.Object);

            var notificationData = new List<Notification>
            {
                new Notification { EmployeeId = employeeId, Message = "New Task Assigned", CreatedAt = DateTime.Now }
            }.AsQueryable();
            _mockNotificationSet = CreateMockDbSet(notificationData);
            _mockContext.Setup(c => c.Notifications).Returns(_mockNotificationSet.Object);

            var result = _controller.GetNotifications(employeeId) as OkObjectResult;
            Assert.NotNull(result);
            Assert.That(result.StatusCode, Is.EqualTo(200));
            Assert.That((result.Value as IEnumerable<object>)?.Count(), Is.EqualTo(1));
        }
        private Mock<DbSet<T>> CreateMockDbSet<T>(IQueryable<T> data) where T : class
        {
            var mockSet = new Mock<DbSet<T>>();
            mockSet.As<IQueryable<T>>().Setup(m => m.Provider).Returns(data.Provider);
            mockSet.As<IQueryable<T>>().Setup(m => m.Expression).Returns(data.Expression);
            mockSet.As<IQueryable<T>>().Setup(m => m.ElementType).Returns(data.ElementType);
            mockSet.As<IQueryable<T>>().Setup(m => m.GetEnumerator()).Returns(data.GetEnumerator());
            return mockSet;
        }
    }
}
