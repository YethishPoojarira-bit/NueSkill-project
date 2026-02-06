using Microsoft.AspNetCore.Mvc;
using Moq;
using OnlineLearning.API.Controllers.v1;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;

namespace OnlineLearning.Tests.Controllers
{
    [TestFixture]
    public class AssignReviewerControllerTests
    {
        private Mock<IReviewerService> _mockService = null!;
        private ReviewersController _controller = null!;

        [SetUp]
        public void Setup()
        {
            _mockService = new Mock<IReviewerService>();
            _controller = new ReviewersController(_mockService.Object);
        }

        [Test]
        public async Task AssignReviewer_Returns_Ok_When_Assignment_Succeeds()
        {
            var dto = new AssignReviewerDto
            {
                SubmissionId = Guid.NewGuid(),
                ReviewerId = Guid.NewGuid()
            };

            _mockService
                .Setup(s => s.AssignReviewerAsync(dto))
                .Returns(Task.CompletedTask);

            var result = await _controller.AssignReviewer(dto) as OkObjectResult;

            Assert.That(result, Is.Not.Null);
            Assert.That(result!.StatusCode, Is.EqualTo(200));

            var json = System.Text.Json.JsonSerializer.Serialize(result.Value);
            Assert.That(json, Does.Contain("Reviewer successfully assigned to submission"));
        }

        [Test]
        public async Task AssignReviewer_Returns_BadRequest_When_Invalid_Model()
        {
            var dto = new AssignReviewerDto();
            _controller.ModelState.AddModelError("SubmissionId", "Required");

            var result = await _controller.AssignReviewer(dto);

            Assert.That(result, Is.InstanceOf<BadRequestObjectResult>());
        }

        [Test]
        public async Task AssignReviewer_Returns_InternalServerError_On_Exception()
        {
            var dto = new AssignReviewerDto
            {
                SubmissionId = Guid.NewGuid(),
                ReviewerId = Guid.NewGuid()
            };

            _mockService
                .Setup(s => s.AssignReviewerAsync(It.IsAny<AssignReviewerDto>()))
                .ThrowsAsync(new Exception("Something went wrong"));

            var result = await _controller.AssignReviewer(dto) as ObjectResult;

            Assert.That(result, Is.Not.Null);
            Assert.That(result!.StatusCode, Is.EqualTo(500));

            if (result.Value is ProblemDetails details)
            {
                Assert.That(details.Detail ?? details.Title, Does.Contain("Something went wrong"));
            }
            else
            {
                var json = System.Text.Json.JsonSerializer.Serialize(result.Value);
                Assert.That(json, Does.Contain("Something went wrong"));
            }
        }
    }
}
