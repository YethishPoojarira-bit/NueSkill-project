using Microsoft.AspNetCore.Mvc;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using System.Net;

namespace OnlineLearning.API.Controllers.v1
{
    [ApiController]
    [ApiVersion("1.0")]
    [Route("api/v1/reviewers")]
    public class ReviewersController : ControllerBase
    {
        private readonly IReviewerService _reviewerService;
        private readonly ILogger<ReviewersController> _logger;

        public ReviewersController(IReviewerService reviewerService, ILogger<ReviewersController> logger)
        {
            _reviewerService = reviewerService;
            _logger = logger;
        }


        [HttpGet]
        public async Task<IActionResult> GetAllReviewers()
        {
            try
            {
                var reviewers = await _reviewerService.GetReviewersAsync();

                if (reviewers == null || !reviewers.Any())
                    return NotFound(new { message = "No reviewers found." });

                return Ok(reviewers);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error fetching reviewers.");
                return Problem(
                    detail: ex.Message,
                    title: "Error fetching reviewers",
                    statusCode: (int)HttpStatusCode.InternalServerError
                );
            }
        }

        [HttpPost("assignments")]
        public async Task<IActionResult> CreateReviewerAssignment([FromBody] AssignReviewerDto dto)
        {
            if (!ModelState.IsValid)
                return BadRequest(ModelState);

            if (dto == null)
                return BadRequest(new { error = "Request body cannot be empty." });

            if (!ModelState.IsValid)
            {
                var errors = ModelState
                    .Where(e => e.Value?.Errors.Count > 0)
                    .Select(e => new { Field = e.Key, Error = e.Value?.Errors.First().ErrorMessage });
                return BadRequest(new { message = "Validation failed.", errors });
            }

            try
            {
                var assignmentId = await _reviewerService.AssignReviewerAsync(dto);
                return CreatedAtAction(
                    nameof(GetAllReviewers),
                    new { id = assignmentId },
                    new { message = "Reviewer successfully assigned to submission.", assignmentId }
                );
            }
            catch (InvalidOperationException ex)
            {
                _logger.LogWarning(ex, "Conflict during reviewer assignment.");
                return Conflict(new { error = ex.Message });
            }
            catch (KeyNotFoundException ex)
            {
                _logger.LogWarning(ex, "Resource not found during reviewer assignment.");
                return NotFound(new { error = ex.Message });
            }
            catch (ArgumentException ex)
            {
                _logger.LogWarning(ex, "Invalid input during reviewer assignment.");
                return BadRequest(new { error = ex.Message });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Unexpected error while assigning reviewer.");
                return Problem(
                    detail: ex.Message,
                    title: "Unexpected error occurred while assigning reviewer",
                    statusCode: (int)HttpStatusCode.InternalServerError
                );
            }
        }

        [HttpPut("assignments/{submissionId:guid}")]
        public async Task<IActionResult> UpdateReviewerAssignment(Guid submissionId, [FromBody] UpdateReviewerDto dto)
        {
            if (submissionId == Guid.Empty)
                return BadRequest(new { error = "Invalid submission ID." });

            if (dto == null)
                return BadRequest(new { error = "Request body cannot be empty." });

            if (!ModelState.IsValid)
            {
                var errors = ModelState
                    .Where(e => e.Value?.Errors.Count > 0)
                    .Select(e => new { Field = e.Key, Error = e.Value?.Errors.First().ErrorMessage });
                return BadRequest(new { message = "Validation failed.", errors });
            }

            try
            {
                var updated = await _reviewerService.UpdateReviewerAsync(submissionId, dto);

                if (!updated)
                    return NotFound(new { error = "Submission not found or no assignment exists." });

                return Ok(new { message = "Reviewer assignment updated successfully." });
            }
            catch (InvalidOperationException ex)
            {
                _logger.LogWarning(ex, "Conflict during reviewer reassignment.");
                return Conflict(new { error = ex.Message });
            }
            catch (ArgumentException ex)
            {
                _logger.LogWarning(ex, "Invalid input during reviewer reassignment.");
                return BadRequest(new { error = ex.Message });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Unexpected error while updating reviewer assignment.");
                return Problem(
                    detail: ex.Message,
                    title: "Unexpected error occurred while updating reviewer assignment",
                    statusCode: (int)HttpStatusCode.InternalServerError
                );
            }
        }

        
        [HttpPost("assign")]
        public async Task<IActionResult> AssignReviewer([FromBody] AssignReviewerDto dto)
        {
            if (dto == null)
                return BadRequest("Request body cannot be empty.");

            if (!ModelState.IsValid)
                return BadRequest(ModelState);

            try

            {

                var notification = await _reviewerService.AssignReviewerAsync(dto);

                return Ok(new
                {
                    message = "Reviewer successfully assigned to submission.",
                    notification
                });
            }
            catch (KeyNotFoundException ex)
            {
                return NotFound(new { error = ex.Message });
            }
            catch (InvalidOperationException ex)
            {
                return Conflict(ex.Message);
            }
            catch (Exception ex)
            {
                return Problem(
                    detail: $"An unexpected error occurred: {ex.Message}",
                    statusCode: StatusCodes.Status500InternalServerError
                );
            }
        }

       
        [HttpGet("overview")]
        public async Task<IActionResult> GetReviewerOverview()
        {
            try
            {
                var overview = await _reviewerService.GetReviewerOverviewAsync();
                if (overview == null || !overview.Any())
                    return Ok(new List<object>());
                return Ok(overview);
            }
            catch (Exception ex)
            {
                return Problem(
                    detail: $"Error fetching reviewer overview: {ex.Message}",
                    statusCode: StatusCodes.Status500InternalServerError
                );
            }
        }

      
        [HttpGet("dashboard-stats")]
        public async Task<IActionResult> GetDashboardStats()
        {
            try
            {
                var stats = await _reviewerService.GetReviewerDashboardStatsAsync();
                return Ok(stats);
            }
            catch (Exception ex)
            {
                return Problem(
                    detail: $"Error fetching dashboard statistics: {ex.Message}",
                    statusCode: StatusCodes.Status500InternalServerError
                );
            }
        }
    }
}
