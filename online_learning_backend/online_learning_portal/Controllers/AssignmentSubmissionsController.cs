using Microsoft.AspNetCore.Authorization;

using Microsoft.AspNetCore.Mvc;

using Microsoft.EntityFrameworkCore;

using OnlineLearning.Application.Interfaces;

using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Enums;


namespace OnlineLearning.API.Controllers.v1

{

    [ApiController]

    [ApiVersion("1.0")]

    [Route("api/v1/assignment/submissions")]

    public class AssignmentSubmissionsController : ControllerBase

    {

        private readonly ISubmissionService _submissionService;

        public AssignmentSubmissionsController(ISubmissionService submissionService)

        {

            _submissionService = submissionService;

        }

        [HttpGet]
        public async Task<IActionResult> GetSubmissions(
            [FromQuery] Guid? employeeId,
            [FromQuery] SubmissionStatus? status)
        {
            try
            {
                if (!employeeId.HasValue && !status.HasValue)
                    return BadRequest("Please provide either an employeeId or a status filter.");

                IEnumerable<SubmissionDto> submissions;

                if (employeeId.HasValue && status.HasValue)
                {
                    var employeeSubs = await _submissionService.GetSubmissionsByEmployee(employeeId.Value);
                    submissions = employeeSubs.Where(s => s.Status == status.Value);
                }

                else if (employeeId.HasValue)
                {
                    submissions = await _submissionService.GetSubmissionsByEmployee(employeeId.Value);
                }
                else
                {
                    submissions = await _submissionService.GetSubmissionsByStatusAsync(status);
                }

                if (submissions == null || !submissions.Any())
                    return NotFound("No submissions found for the given criteria.");

                return Ok(submissions);
            }

            catch (Exception ex)

            {

                return Problem($"An error occurred while fetching submissions: {ex.Message}");

            }

        }

        [HttpPost]

        public async Task<IActionResult> CreateSubmission([FromBody] CreateSubmissionDto dto)

        {

            if (dto == null)

                return BadRequest("Submission payload is required.");

            if (!ModelState.IsValid)

                return BadRequest(ModelState);

            try

            {

                foreach (var response in dto.Responses)

                {

                    if (!string.IsNullOrWhiteSpace(response.GitHubUrl) &&

                        !IsValidGitHubUrl(response.GitHubUrl))

                    {

                        return BadRequest($"Invalid GitHub URL format: {response.GitHubUrl}");

                    }

                }

                var submissionId = await _submissionService.CreateSubmissionAsync(dto);

                return Ok(new

                {

                    SubmissionId = submissionId,

                    Message = "Submission created successfully."

                });

            }

            catch (KeyNotFoundException ex)

            {

                return NotFound(ex.Message);

            }

            catch (InvalidOperationException ex)

            {

                return BadRequest(ex.Message);

            }

            catch (DbUpdateException ex)

            {

                return Problem($"Database error: {ex.InnerException?.Message ?? ex.Message}");

            }

            catch (Exception ex)

            {

                return Problem($"An unexpected error occurred: {ex.Message}");

            }

        }

        private bool IsValidGitHubUrl(string gitHubUrl)

        {
            return Uri.TryCreate(gitHubUrl, UriKind.Absolute, out var uriResult)
                   && uriResult.Host.Contains("github.com", StringComparison.OrdinalIgnoreCase);
        }

    }

}

