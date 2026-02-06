using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.Application.Interfaces
{
    public interface IUserService
    {
        Task<Employee> GetOrCreateUserAsync(string email);
  
        Task<Employee?> GetUserByEmailAsync(string email);
        Task UpdateUserAsync(Employee employee);
        Task UpdateUserRoleInDbAsync(string email, string newRole);
     
    }
}
