using OnlineLearning.Domain.Dto;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace OnlineLearning.Application.Interfaces
{
    public interface IFirebaseAuthService
    {
        Task<FirebaseTokenDto> VerifyFirebaseTokenAsync(string idToken);

        Task AssignUserRoleAsync(string uid, string role);

        Task<string> GetUserRoleAsync(string uid);

        Task<List<EmployeeDto>> GetAllUsersWithRolesAsync();
    }
}
