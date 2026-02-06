using Microsoft.AspNetCore.Mvc;
using Moq;
using OnlineLearning.API.Controllers.v1;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Enums;

namespace OnlineLearning.Tests.Controllers
{
    [TestFixture]
    public class AssignmentSubmissionsControllerTests
    {
        private Mock<ISubmissionService> _mockService = null!;
        private AssignmentSubmissionsController _controller = null!;

        [SetUp]
        public void Setup()
        {
            _mockService = new Mock<ISubmissionService>();
            _controller = new AssignmentSubmissionsController(_mockService.Object);
        }

        [Test]
        public async Task GetSubmissions_ByEmployee_Returns_OK_With_Data()
        {
            var employeeId = Guid.NewGuid();
            _mockService.Setup(s => s.GetSubmissionsByEmployee(employeeId))
                .ReturnsAsync(new List<SubmissionDto>
                {
                    new SubmissionDto { Title = "React Task", Status = SubmissionStatus.ReadyforReview }
                });

            var result = await _controller.GetSubmissions(employeeId, null) as OkObjectResult;

            Assert.That(result, Is.Not.Null);
            Assert.That(result!.StatusCode, Is.EqualTo(200));
        }

        [Test]
        public async Task GetSubmissions_ByStatus_Returns_OK_With_Data()
        {
            _mockService.Setup(s => s.GetSubmissionsByStatusAsync(SubmissionStatus.InReview))
                .ReturnsAsync(new List<SubmissionDto>
                {
                    new SubmissionDto { Title = "Angular Task", Status = SubmissionStatus.InReview }
                });

            var result = await _controller.GetSubmissions(null, SubmissionStatus.InReview) as OkObjectResult;

            Assert.That(result, Is.Not.Null);
            Assert.That(result!.StatusCode, Is.EqualTo(200));
        }

        [Test]
        public async Task GetSubmissions_ByEmployeeAndStatus_Returns_Filtered_OK()
        {
            var employeeId = Guid.NewGuid();

            var submissions = new List<SubmissionDto>
            {
                new SubmissionDto { Title = "React", Status = SubmissionStatus.ReadyforReview },
                new SubmissionDto { Title = "Angular", Status = SubmissionStatus.Reviewed }
            };

            _mockService.Setup(s => s.GetSubmissionsByEmployee(employeeId))
                .ReturnsAsync(submissions);

            var result = await _controller.GetSubmissions(employeeId, SubmissionStatus.ReadyforReview) as OkObjectResult;

            Assert.That(result, Is.Not.Null);
            var filtered = result!.Value as IEnumerable<SubmissionDto>;
            Assert.That(filtered!.Count(), Is.EqualTo(1));
            Assert.That(filtered.First().Status, Is.EqualTo(SubmissionStatus.ReadyforReview));
        }

        [Test]
        public async Task GetSubmissions_Returns_NotFound_When_Empty()
        {
            var employeeId = Guid.NewGuid();
            _mockService.Setup(s => s.GetSubmissionsByEmployee(employeeId))
                .ReturnsAsync(new List<SubmissionDto>());

            var result = await _controller.GetSubmissions(employeeId, null);
            Assert.That(result, Is.InstanceOf<NotFoundObjectResult>());
        }

        [Test]
        public async Task GetSubmissions_Returns_BadRequest_When_NoParams()
        {
            var result = await _controller.GetSubmissions(null, null);
            Assert.That(result, Is.InstanceOf<BadRequestObjectResult>());
        }

        [Test]
        public async Task GetSubmissions_Returns_InternalServerError_On_Exception()
        {
            var employeeId = Guid.NewGuid();
            _mockService.Setup(s => s.GetSubmissionsByEmployee(employeeId))
                .ThrowsAsync(new Exception("DB error"));

            var result = await _controller.GetSubmissions(employeeId, null) as ObjectResult;
            Assert.That(result, Is.Not.Null);
            Assert.That(result!.StatusCode, Is.EqualTo(500));
        }

        [Test]
        public async Task CreateSubmission_Returns_OK_On_Success()
        {
            var dto = new CreateSubmissionDto
            {
                AssignmentId = Guid.NewGuid(),
                EmployeeId = Guid.NewGuid(),
                EmployeeName = "Sai Rohith",
                Responses = new List<ResponseDto>()
            };

            var submissionId = Guid.NewGuid();
            _mockService.Setup(s => s.CreateSubmissionAsync(dto))
                .ReturnsAsync(submissionId);

            var result = await _controller.CreateSubmission(dto) as OkObjectResult;

            Assert.That(result, Is.Not.Null);
            Assert.That(result!.StatusCode, Is.EqualTo(200));
        }

        [Test]
        public async Task CreateSubmission_Returns_BadRequest_When_Null()
        {
            var result = await _controller.CreateSubmission(null);
            Assert.That(result, Is.InstanceOf<BadRequestObjectResult>());
        }

        [Test]
        public async Task CreateSubmission_Returns_BadRequest_For_InvalidGitHubUrl()
        {
            var dto = new CreateSubmissionDto
            {
                AssignmentId = Guid.NewGuid(),
                EmployeeId = Guid.NewGuid(),
                EmployeeName = "Sai",
                Responses = new List<ResponseDto>
                {
                    new ResponseDto { QuestionId = Guid.NewGuid(), GitHubUrl = "htp://invalid" }
                }
            };

            var result = await _controller.CreateSubmission(dto);
            Assert.That(result, Is.InstanceOf<BadRequestObjectResult>());
        }

        [Test]
        public async Task CreateSubmission_Returns_InternalServerError_On_Exception()
        {
            var dto = new CreateSubmissionDto
            {
                AssignmentId = Guid.NewGuid(),
                EmployeeId = Guid.NewGuid(),
                EmployeeName = "Sai Rohith",
                Responses = new List<ResponseDto>()
            };

            _mockService.Setup(s => s.CreateSubmissionAsync(It.IsAny<CreateSubmissionDto>()))
                .ThrowsAsync(new Exception("DB failure"));

            var result = await _controller.CreateSubmission(dto) as ObjectResult;

            Assert.That(result, Is.Not.Null);
            Assert.That(result!.StatusCode, Is.EqualTo(500));
        }
    }
}
