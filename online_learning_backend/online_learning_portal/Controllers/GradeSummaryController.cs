using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Extensions.Logging;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using System;
using System.Threading.Tasks;

namespace OnlineLearning.API.Controllers
{
    [Route("api/v1/grade/summary")]
    [ApiController]
    public class GradeSummaryController : ControllerBase
    {
        private readonly IGradeSummaryService _gradeSummaryService;
        private readonly ILogger<GradeSummaryController> _logger;

        public GradeSummaryController(IGradeSummaryService gradeSummaryService, ILogger<GradeSummaryController> logger)
        {
            _gradeSummaryService = gradeSummaryService;
            _logger = logger;
        }

        [HttpGet("{submissionId}")]
        public async Task<IActionResult> GetGradeSummary(Guid submissionId, [FromQuery] Guid employeeId)
        {
            try
            {
                if (submissionId == Guid.Empty || employeeId == Guid.Empty)
                {
                    return BadRequest("SubmissionId and EmployeeId must be provided.");
                }

                GradingSummaryReviewDto summary = await _gradeSummaryService.GetGradingSummaryAsync(submissionId, employeeId);

                if (summary == null)
                {
                    return NotFound("No grading summary found for this submission or employee.");
                }

                return Ok(summary);
            }
            catch (Exception ex)
            {
                
                _logger.LogError(ex, "Error fetching grading summary for Submissions", submissionId, employeeId);

               
                return BadRequest("An error occurred while fetching the grading summary. Please try again later.");
            }
        }
    }
}
