using Microsoft.AspNetCore.Mvc;
using System;
using System.Linq;
using OnlineLearning.Infrastructure.Persistence;

[ApiController]
[ApiVersion("1.0")]
[Route("api/v1/notifications")]
public class ConsultantNotificationController : ControllerBase
{
    private readonly ApplicationDbContext _context;

    public ConsultantNotificationController(ApplicationDbContext context)
    {
        _context = context;
    }

    [HttpGet]
    public IActionResult GetNotifications([FromQuery] Guid employeeId)
    {
        if (employeeId == Guid.Empty)
        {
            return BadRequest("EmployeeId is required and must be a valid GUID.");
        }

        bool employeeExists = _context.Employees.Any(e => e.EmployeeId == employeeId);
        if (!employeeExists)
        {
            return NotFound("Employee not found.");
        }
        var notifications = _context.Notifications
            .Where(n => n.EmployeeId == employeeId)
            .OrderByDescending(n => n.CreatedAt)
            .Take(5)
            .Select(n => new
            {
                n.Message,
                n.SubmissionId,
                n.CreatedAt
            })
            .ToList();

        return Ok(notifications);
    }
}
