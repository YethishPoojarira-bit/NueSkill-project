using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.API.Controllers.v1
{
    [ApiController]
    [ApiVersion("1.0")]
    [Route("api/v1/auth")]
    public class AuthController : ControllerBase
    {
        private readonly IFirebaseAuthService _firebaseAuth;
        private readonly IUserService _userService;

        public AuthController(IFirebaseAuthService firebaseAuth, IUserService userService)
        {
            _firebaseAuth = firebaseAuth;
            _userService = userService;
        }

        [HttpPost("login")]
        [ProducesResponseType(typeof(Employee), 200)]
        [ProducesResponseType(400)]
        [ProducesResponseType(401)]
        public async Task<IActionResult> Login([FromBody] AuthRequestDto request)
        {
            if (request == null || string.IsNullOrWhiteSpace(request.Token))
                return BadRequest(new { message = "Missing or invalid token" });

            try
            {
                var decoded = await _firebaseAuth.VerifyFirebaseTokenAsync(request.Token);

                if (string.IsNullOrEmpty(decoded.Email))
                    return Unauthorized(new { message = "Firebase token missing email claim" });

                var employee = await _userService.GetOrCreateUserAsync(decoded.Email);

                if (employee == null)
                    return Unauthorized(new { message = "User could not be created or found" });

                return Ok(new
                {
                    employeeId = employee.EmployeeId,
                    name = employee.Name,
                    email = employee.Email,
                    role = employee.Role
                });
            }
            catch (Exception ex)
            {
                return Unauthorized(new { message = $"Authentication failed: {ex.Message}" });
            }
        }

        [HttpPost("register")]
        [ProducesResponseType(typeof(Employee), 200)]
        [ProducesResponseType(400)]
        public async Task<IActionResult> Register([FromBody] AuthRegisterDto request)
        {
            if (request == null || string.IsNullOrWhiteSpace(request.Token) || string.IsNullOrWhiteSpace(request.Email))
                return BadRequest(new { message = "Missing required fields" });

            try
            {
                var decoded = await _firebaseAuth.VerifyFirebaseTokenAsync(request.Token);

                if (string.IsNullOrEmpty(decoded.Email))
                    return Unauthorized(new { message = "Invalid Firebase token" });

                var employee = await _userService.GetOrCreateUserAsync(decoded.Email);

                if (employee == null)
                    return BadRequest(new { message = "Failed to create or fetch user" });

                employee.Name = $"{request.FirstName}";
                employee.Role = "consultant";

                await _userService.UpdateUserAsync(employee);

                return Ok(new
                {
                    message = "User registered successfully",
                    email = decoded.Email,
                    role = employee.Role
                });
            }
            catch (Exception ex)
            {
                return StatusCode(500, new { message = "Registration failed", error = ex.Message });
            }
        }
    }
}
