using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Constants;
using OnlineLearning.Infrastructure.Models;
using OnlineLearning.Infrastructure.Persistence;



namespace OnlineLearning.Application.Services
{
    public class UserService : IUserService
    {
        private readonly ApplicationDbContext _context;

        public UserService(ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<Employee> GetOrCreateUserAsync(string email)
        {
            var normalizedEmail = email.Trim().ToLower();

            var employee = await _context.Employees
                .FirstOrDefaultAsync(e => e.Email.ToLower() == normalizedEmail);

            if (employee == null)
            {
                employee = new Employee
                {
                    Name = normalizedEmail.Split('@')[0],
                    Email = email,
                    Role = Roles.Consultant
                };

                await _context.Employees.AddAsync(employee);
                await _context.SaveChangesAsync();
            }

            return employee;
        }

        public async Task<Employee?> GetUserByEmailAsync(string email)
        {
            var normalizedEmail = email.Trim().ToLower();
            return await _context.Employees
                .FirstOrDefaultAsync(e => e.Email.ToLower() == normalizedEmail);
        }

        public async Task UpdateUserAsync(Employee employee)
        {
            _context.Employees.Update(employee);
            await _context.SaveChangesAsync();
        }

        public async Task UpdateUserRoleInDbAsync(string email, string newRole)
        {
            var normalizedEmail = email.Trim().ToLower();
            var user = await _context.Employees
                .FirstOrDefaultAsync(u => u.Email.ToLower() == normalizedEmail);

            if (user == null)
            {
                user = new Employee
                {
                    Name = normalizedEmail.Split('@')[0],
                    Email = email,
                    Role = newRole
                };
                await _context.Employees.AddAsync(user);
                await _context.SaveChangesAsync();
                return;
            }

            if (user.Role != newRole)
            {
                user.Role = newRole;
                await _context.SaveChangesAsync();
            }
        }
    }
}
