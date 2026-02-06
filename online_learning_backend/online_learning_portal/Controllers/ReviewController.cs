using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OnlineLearning.Application.Interfaces;

using OnlineLearning.Domain.Dto.Review;

using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Dto.Review;
using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using OnlineLearning.Domain.Enums;
using OnlineLearning.Application.Services;


namespace online_learning_portal.Controllers
{
    [ApiController]
    [Route("api/v1/review")]
    public class ReviewController : ControllerBase
    {

        private readonly IReviewService _reviewService;
        public ReviewController(IReviewService reviewService)

        {
            _reviewService = reviewService;
        }

        [HttpGet("queue/{reviewerId}")]
        public async Task<IActionResult> GetPendingSubmissions(
            [FromRoute] Guid reviewerId,
            [FromQuery] int page = 1,
            [FromQuery] int limit = 5,
            [FromQuery] string? search = null,
            [FromQuery] Guid? practiceId = null,
            [FromQuery] Guid? skillId = null,
            [FromQuery] string? status = null)
        {
            try
            {                SubmissionStatus? statusEnum = null;
                if (!string.IsNullOrWhiteSpace(status))
                {
                    statusEnum = ReviewService.GetSubmissionEnumValue(status);
                }

                var request = new ReviewQueueRequestDto
                {
                    Page = page,
                    Limit = limit,
                    Search = search,
                    PracticeId = practiceId,
                    SkillId = skillId,
                    Status = statusEnum
                };

                var result = await _reviewService.GetPendingSubmissionsForReviewer(reviewerId, request);
                return Ok(result);
            }
            catch (Exception ex)
            {
                return StatusCode(500, new { message = "An error occurred", error = ex.Message });
            }
        }

        [HttpGet("details/{submissionId}")]
        public async Task<IActionResult> GetSubmissionDetails(Guid submissionId)
        {
            var result = await _reviewService.GetSubmissionDetails(submissionId);
            return Ok(result);
        }
        [HttpPost("submit")]
        public async Task<IActionResult> SubmitAllReviews([FromBody] ReviewSubmitDto dto)
        {
            if (dto == null)
                return BadRequest("Invalid payload.");
            Guid reviewerId;
            if (User?.Identity?.IsAuthenticated == true)
            {
                reviewerId = Guid.Parse(User.FindFirst("employeeId")?.Value ?? Guid.Empty.ToString());
            }
            else if (Request.Headers.TryGetValue("ReviewerId", out var headerValue))
            {
                reviewerId = Guid.Parse(headerValue);

            }

            else

            {

                return Unauthorized("Reviewer ID not found.");

            }
            await _reviewService.SubmitAllReviews(dto, reviewerId);
            return Ok(new { message = "All reviews submitted successfully." });
        }

        [HttpGet("dashboard")]
        public async Task<IActionResult> GetPracticeLeadDashboard([FromQuery] Guid? skillId, [FromQuery] int? days)
        {
            var result = await _reviewService.GetPracticeLeadDashboardData(skillId, days);

            if (result == null)
                return NotFound(new { message = "No dashboard data found." });

            return Ok(result);
        }
    }
}
