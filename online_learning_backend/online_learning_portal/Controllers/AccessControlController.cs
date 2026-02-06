using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OnlineLearning.API.Dto.Admin;
using OnlineLearning.Application.Interfaces;

namespace OnlineLearning.API.Controllers.v1
{
    [ApiController]
    [ApiVersion("1.0")]
    [Route("api/v1/admin/roles")]
    //[Authorize(Policy = "AdminOnly")]
    public class RolesController : ControllerBase
    {
        private readonly IFirebaseAuthService _firebaseAuthService;
        private readonly ILogger<RolesController> _logger;

        public RolesController(IFirebaseAuthService firebaseAuthService, ILogger<RolesController> logger)
        {
            _firebaseAuthService = firebaseAuthService;
            _logger = logger;
        }

        [HttpPost]
        public async Task<IActionResult> AssignRole([FromBody] AssignRoleRequestDto request)
        {
            if (string.IsNullOrWhiteSpace(request.Email) || string.IsNullOrWhiteSpace(request.Role))
                return BadRequest(new { message = "Email and role are required." });

            try
            {
                var user = await FirebaseAdmin.Auth.FirebaseAuth.DefaultInstance.GetUserByEmailAsync(request.Email);
                var normalizedRole = request.Role.Trim().ToLower();

                await _firebaseAuthService.AssignUserRoleAsync(user.Uid, normalizedRole);

                return Ok(new
                {
                    message = $"Role '{normalizedRole}' successfully assigned to {request.Email}.",
                    email = request.Email,
                    role = normalizedRole
                });
            }
            catch (FirebaseAdmin.Auth.FirebaseAuthException ex)
            {
                _logger.LogWarning(ex, "User not found while assigning role.");
                return NotFound(new
                {
                    message = $"No Firebase user found with email '{request.Email}'.",
                    error = ex.Message
                });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Unexpected error while assigning user role.");
                return StatusCode(500, new
                {
                    message = "An unexpected error occurred while assigning the role.",
                    error = ex.Message
                });
            }
        }
    }
}
