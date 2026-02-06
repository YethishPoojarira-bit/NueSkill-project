using NUnit.Framework;
using Moq;
using Microsoft.AspNetCore.Mvc;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.API.Controllers;
using OnlineLearning.Domain.Dto;

namespace OnlineLearning.Tests.Controllers
{
    [TestFixture]
    public class SubmissionsControllerTests
    {
        private Mock<ISubmissionService> _mockService;
        private AssignmentSubmissionsController _controller;

        [SetUp]
        public void Setup()
        {
            _mockService = new Mock<ISubmissionService>();
            _controller = new AssignmentSubmissionsController(_mockService.Object);
        }

        [Test]

        public async Task GetSubmissions_WithValidConsultantId_ReturnsOkResult()
        {
            var consultantId = 1;
            var submissions = new List<SubmissionDto>
            {
                new SubmissionDto { Title = ".Net Fundamentals", Type = "MCQ", SubmittedAt = System.DateTime.UtcNow, Score = 4 }
            };

            _mockService.Setup(s => s.GetSubmissionsByConsultant(consultantId))
                        .ReturnsAsync(submissions);

            var result = await _controller.GetSubmissions(consultantId);

            Assert.IsTrue(result is OkObjectResult);
        }
        [Test]

        public async Task GetSubmissions_WithNoSubmissions_ReturnsOkWithEmptyList()
        {
            var consultantId = 2;
            var emptyList = new List<SubmissionDto>();

            _mockService.Setup(s => s.GetSubmissionsByConsultant(consultantId))
                        .ReturnsAsync(emptyList);

            var result = await _controller.GetSubmissions(consultantId);

            Assert.IsTrue(result is OkObjectResult);

            var okResult = result as OkObjectResult;
            Assert.IsNotNull(okResult);
            Assert.IsEmpty((IEnumerable<SubmissionDto>)okResult.Value);
        }


    }
}
