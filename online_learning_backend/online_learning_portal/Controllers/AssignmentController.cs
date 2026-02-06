using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OnlineLearning.Application.Interfaces;

namespace OnlineLearning.API.Controllers.v1
{

    [ApiController]
    [ApiVersion("1.0")]
    [Route("api/v1/assignments")]
    public class AssignmentsController : ControllerBase
    {
        private readonly IAssignmentService _assignmentService;

        public AssignmentsController(IAssignmentService assignmentService)
        {
            _assignmentService = assignmentService;
        }
      
        [HttpGet]
        public async Task<IActionResult> GetAssignments(
            [FromQuery] Guid? practicesId,
            [FromQuery] Guid? skillId)
        {
            if (practicesId.HasValue && skillId.HasValue)
            {
                var result = await _assignmentService.GetAssignmentsByPracticeAndSkillAsync(practicesId.Value, skillId.Value);
                return result.Any() ? Ok(result) : NotFound("No assignments found for this practice and skill.");
            }

            if (practicesId.HasValue)
            {
                var result = await _assignmentService.GetAssignmentsByPracticeAsync(practicesId.Value);
                return result.Any() ? Ok(result) : NotFound("No assignments found for this practice.");
            }

            if (skillId.HasValue)
            {
                var result = await _assignmentService.GetAssignmentsBySkillAsync(skillId.Value);
                return result.Any() ? Ok(result) : NotFound("No assignments found for this skill.");
            }

            var all = await _assignmentService.GetAllAssignmentsAsync();
            return all.Any() ? Ok(all) : NotFound("No assignments found.");
        }
    }
}
