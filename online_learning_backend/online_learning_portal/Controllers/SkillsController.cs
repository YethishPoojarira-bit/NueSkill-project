using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using OnlineLearning.Infrastructure.Persistence;
using System;
using System.Linq;
using System.Threading.Tasks;

namespace online_learning_portal.Controllers
{
    [ApiController]
    [Route("api/v1/skills")]
    public class SkillsController : ControllerBase
    {
        private readonly ApplicationDbContext _context;

        public SkillsController(ApplicationDbContext context)
        {
            _context = context;
        }


        [HttpGet]
        public async Task<IActionResult> GetAllSkills()
        {
            try
            {
                var skills = await _context.Skills
                    .Select(s => new
                    {
                        SkillId = s.SkillId,
                        Name = s.Name
                    })
                    .OrderBy(s => s.Name)
                    .ToListAsync();

                if (!skills.Any())
                    return NotFound("No skills found.");

                return Ok(skills);
            }
            catch (Exception ex)
            {
                return StatusCode(500, new { message = "Error retrieving skills.", error = ex.Message });
            }
        }

    }
}
