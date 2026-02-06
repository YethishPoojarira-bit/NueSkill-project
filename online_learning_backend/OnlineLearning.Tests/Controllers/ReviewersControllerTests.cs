using Microsoft.AspNetCore.Mvc;
using Moq;
using OnlineLearning.API.Controllers.v1;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
namespace OnlineLearning.Tests.Controllers
{
    [TestFixture]
    public class ReviewersControllerTests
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
        public async Task GetReviewers_Returns_OK_With_List()
        {
            _mockService.Setup(s => s.GetReviewersAsync())
                .ReturnsAsync(new List<ReviewerDto> { new ReviewerDto { Name = "Sai Rohith" } });

            var result = await _controller.GetReviewers() as OkObjectResult;
            Assert.That(result, Is.Not.Null);
            Assert.That(result!.StatusCode, Is.EqualTo(200));
        }

        [Test]
        public async Task GetReviewers_Returns_NotFound_When_Empty()
        {
            _mockService.Setup(s => s.GetReviewersAsync()).ReturnsAsync(new List<ReviewerDto>());
            var result = await _controller.GetReviewers();
            Assert.That(result, Is.InstanceOf<NotFoundObjectResult>());
        }
    }
}
