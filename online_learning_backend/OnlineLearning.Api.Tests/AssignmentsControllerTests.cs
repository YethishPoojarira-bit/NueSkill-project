using Microsoft.AspNetCore.Mvc;
using Moq;
using NUnit.Framework;
using OnlineLearning.API.Controllers.v1;
using OnlineLearning.Application.Interfaces;


namespace OnlineLearning.Tests.Controllers
{
    [TestFixture]
    public class AssignmentsControllerTests
    {
        private Mock<IAssignmentService> _mockService;
        private AssignmentsController _controller;

        [SetUp]
        public void Setup()
        {
            _mockService = new Mock<IAssignmentService>();
            _controller = new AssignmentsController(_mockService.Object);
        }

        [Test]
        public async Task GetAssignments_ById_ReturnsOk_WhenAssignmentFound()
        {
            var fakeAssignment = new AssignmentDto { AssignmentId = 1, Title = "Test Assignment" };

            _mockService.Setup(s => s.GetAssignmentByIdAsync(1))
                        .ReturnsAsync(fakeAssignment);

            var result = await _controller.GetAssignments(1, null, null);

            var okResult = result as OkObjectResult;
            Assert.IsNotNull(okResult);
            Assert.AreEqual(fakeAssignment, okResult.Value);
        }

        [Test]
        public async Task GetAssignments_ById_ReturnsNotFound_WhenAssignmentNotFound()
        {
            _mockService.Setup(s => s.GetAssignmentByIdAsync(99))
                        .ReturnsAsync((AssignmentDto)null);

            var result = await _controller.GetAssignments(99, null, null);

            var notFound = result as NotFoundObjectResult;
            Assert.IsNotNull(notFound);
            StringAssert.Contains("not found", notFound.Value!.ToString());
        }

        [Test]
        public async Task GetAssignments_ByPracticeAndSkill_ReturnsOk_WhenResultsFound()
        {
            var fakeAssignments = new List<AssignmentDto>
            {
                new AssignmentDto { AssignmentId = 2, Title = "Practice Skill Test" }
            };

            _mockService.Setup(s => s.GetAssignmentsByPracticeAndSkillAsync(1, 2))
                        .ReturnsAsync(fakeAssignments);

            var result = await _controller.GetAssignments(null, 1, 2);

            var okResult = result as OkObjectResult;
            Assert.IsNotNull(okResult);
            Assert.AreEqual(1, ((IEnumerable<AssignmentDto>)okResult.Value!).Count());
        }

        [Test]
        public async Task GetAssignments_ByPracticeAndSkill_ReturnsNotFound_WhenNoResults()
        {
            _mockService.Setup(s => s.GetAssignmentsByPracticeAndSkillAsync(1, 2))
                        .ReturnsAsync(new List<AssignmentDto>());

            var result = await _controller.GetAssignments(null, 1, 2);

            Assert.IsInstanceOf<NotFoundObjectResult>(result);
        }

        [Test]
        public async Task GetAssignments_ByPractice_ReturnsOk_WhenResultsFound()
        {
            var fakeAssignments = new List<AssignmentDto>
            {
                new AssignmentDto { AssignmentId = 3, Title = "Practice Test" }
            };

            _mockService.Setup(s => s.GetAssignmentsByPracticeAsync(1))
                        .ReturnsAsync(fakeAssignments);

            var result = await _controller.GetAssignments(null, 1, null);

            var okResult = result as OkObjectResult;
            Assert.IsNotNull(okResult);
            Assert.AreEqual(1, ((IEnumerable<AssignmentDto>)okResult.Value!).Count());
        }

        [Test]
        public async Task GetAssignments_BySkill_ReturnsOk_WhenResultsFound()
        {
            var fakeAssignments = new List<AssignmentDto>
            {
                new AssignmentDto { AssignmentId = 4, Title = "Skill Test"}
            };

            _mockService.Setup(s => s.GetAssignmentsBySkillAsync(2))
                        .ReturnsAsync(fakeAssignments);

            var result = await _controller.GetAssignments(null, null, 2);

            var okResult = result as OkObjectResult;
            Assert.IsNotNull(okResult);
            Assert.AreEqual(1, ((IEnumerable<AssignmentDto>)okResult.Value!).Count());
        }

        [Test]
        public async Task GetAssignments_All_ReturnsOk_WhenResultsFound()
        {
            var fakeAssignments = new List<AssignmentDto>
            {
                new AssignmentDto { AssignmentId = 5, Title = "All Test" }
            };

            _mockService.Setup(s => s.GetAllAssignmentsAsync())
                        .ReturnsAsync(fakeAssignments);

            var result = await _controller.GetAssignments(null, null, null);

            var okResult = result as OkObjectResult;
            Assert.IsNotNull(okResult);
            Assert.AreEqual(1, ((IEnumerable<AssignmentDto>)okResult.Value!).Count());
        }

        [Test]
        public async Task GetAssignments_All_ReturnsNotFound_WhenNoResults()
        {
            _mockService.Setup(s => s.GetAllAssignmentsAsync())
                        .ReturnsAsync(new List<AssignmentDto>());

            var result = await _controller.GetAssignments(null, null, null);

            Assert.IsInstanceOf<NotFoundObjectResult>(result);
        }
    }
}
