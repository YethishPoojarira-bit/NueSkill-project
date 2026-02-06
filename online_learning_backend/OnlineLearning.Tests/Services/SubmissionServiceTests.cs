using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using OnlineLearning.Application.Services;
using OnlineLearning.Domain.Enums;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;

namespace OnlineLearning.Tests.Services
{
    [TestFixture]
    public class SubmissionServiceTests
    {
        private ApplicationDbContext _context = null!;
        private SubmissionService _service = null!;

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
            _service = new SubmissionService(_context);
        }

        [TearDown]
        public void TearDown()
        {
            _context?.Dispose();
        }

        [Test]
        public async Task GetSubmissionsByStatusAsync_Returns_Correct_Filtered_Results()
        {
            var assignment = new Assignment { AssignmentId = Guid.NewGuid(), Title = "C# Test", Type = "MCQ" };

            _context.AssignmentSubmissions.AddRange(
                new AssignmentSubmission
                {
                    SubmissionId = Guid.NewGuid(),
                    Assignment = assignment,
                    Status = "ReadyforReview",
                    SubmittedAt = DateTime.UtcNow.AddDays(-1)
                },
                new AssignmentSubmission
                {
                    SubmissionId = Guid.NewGuid(),
                    Assignment = assignment,
                    Status = "InReview",
                    SubmittedAt = DateTime.UtcNow
                }
            );
            await _context.SaveChangesAsync();

            var result = await _service.GetSubmissionsByStatusAsync(SubmissionStatus.InReview);

            Assert.That(result.Count(), Is.EqualTo(1));
            Assert.That(result.First().Status, Is.EqualTo(SubmissionStatus.InReview));
        }

        [Test]
        public async Task GetSubmissionsByEmployeeAsync_Returns_Correct_Data()
        {
            var employeeId = Guid.NewGuid();
            var assignment = new Assignment { AssignmentId = Guid.NewGuid(), Title = "React", Type = "Mixed" };

            _context.AssignmentSubmissions.Add(new AssignmentSubmission
            {
                SubmissionId = Guid.NewGuid(),
                SubmittedBy = employeeId,
                Assignment = assignment,
                Status = "Reviewed",
                SubmittedAt = DateTime.UtcNow
            });
            await _context.SaveChangesAsync();

            var result = await _service.GetSubmissionsByEmployee(employeeId);

            Assert.That(result, Is.Not.Empty);
            Assert.That(result.First().Title, Is.EqualTo("React"));
        }
    }
}
