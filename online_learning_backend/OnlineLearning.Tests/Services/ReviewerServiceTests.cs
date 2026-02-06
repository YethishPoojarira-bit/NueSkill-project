using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using OnlineLearning.Application.Services;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;

namespace OnlineLearning.Tests.Services
{
    [TestFixture]
    public class ReviewerServiceTests
    {
        private ApplicationDbContext _context = null!;
        private ReviewerService _service = null!;

        [SetUp]
        public void Setup()
        {
            var options = new DbContextOptionsBuilder<ApplicationDbContext>()
                .UseInMemoryDatabase(Guid.NewGuid().ToString())
                .UseInternalServiceProvider(new ServiceCollection()
                    .AddEntityFrameworkInMemoryDatabase()
                    .BuildServiceProvider())
                .Options;

            _context = new ApplicationDbContext(options);
            _service = new ReviewerService(_context);
        }

        [TearDown]
        public void TearDown()
        {
            _context?.Dispose();
        }

        [Test]
        public async Task GetReviewersAsync_Returns_List()
        {
            _context.AssignmentReviewers.Add(new AssignmentReviewer
            {
                AssignmentReviewerId = Guid.NewGuid(),
                CreatedAt = DateTime.UtcNow,
                Reviewer = new Employee { Name = "Sai Rohith", Email = "SaiRohith@gamil.com" }
            });
            await _context.SaveChangesAsync();

            var result = await _service.GetReviewersAsync();

            Assert.That(result.Count(), Is.EqualTo(1));
            Assert.That(result.First().Name, Is.EqualTo("Sai Rohith"));
        }

        [Test]
        public async Task AssignReviewerAsync_Creates_Entry_In_DB()
        {
            var submission = new AssignmentSubmission
            {
                SubmissionId = Guid.NewGuid(),
                Status = "ReadyforReview",
                SubmittedAt = DateTime.UtcNow
            };

            var reviewer = new AssignmentReviewer
            {
                AssignmentReviewerId = Guid.NewGuid(),
                CreatedAt = DateTime.UtcNow
            };

            _context.AssignmentSubmissions.Add(submission);
            _context.AssignmentReviewers.Add(reviewer);
            await _context.SaveChangesAsync();

            await _service.AssignReviewerAsync(new Domain.Dto.AssignReviewerDto
            {
                SubmissionId = submission.SubmissionId,
                ReviewerId = reviewer.AssignmentReviewerId
            });

            var assigned = _context.AssignedSubmissions.FirstOrDefault();
            Assert.That(assigned, Is.Not.Null);
            Assert.That(assigned!.SubmissionId, Is.EqualTo(submission.SubmissionId));
        }
    }
}
