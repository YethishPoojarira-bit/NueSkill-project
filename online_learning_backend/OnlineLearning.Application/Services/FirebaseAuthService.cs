using FirebaseAdmin;
using FirebaseAdmin.Auth;
using Google.Apis.Auth.OAuth2;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Constants;

namespace OnlineLearning.Application.Services
{
    public class FirebaseAuthService : IFirebaseAuthService
    {
        private readonly FirebaseAuth _auth;
        private readonly IUserService _userService;

        public FirebaseAuthService(IUserService userService)
        {
            _auth = FirebaseAuth.DefaultInstance;
            _userService = userService;
        }

        public async Task<FirebaseTokenDto> VerifyFirebaseTokenAsync(string idToken)
        {
            var decoded = await _auth.VerifyIdTokenAsync(idToken);
            var user = await _auth.GetUserAsync(decoded.Uid);

            var email = user.Email ?? decoded.Claims.GetValueOrDefault("email")?.ToString();
            if (!string.IsNullOrEmpty(email))
                await _userService.GetOrCreateUserAsync(email);

            return new FirebaseTokenDto
            {
                Uid = decoded.Uid,
                Email = email,
                Claims = decoded.Claims
            };
        }

        public async Task AssignUserRoleAsync(string uid, string role)
        {
            if (string.IsNullOrWhiteSpace(uid))
                throw new ArgumentException("Invalid UID.");

            if (string.IsNullOrWhiteSpace(role))
                throw new ArgumentException("Role cannot be empty.");

            role = role.Trim().ToLower();
            if (!Roles.AllRoles.Contains(role))
                throw new InvalidOperationException($"Invalid role: {role}");

            var user = await _auth.GetUserAsync(uid);
            if (user == null || string.IsNullOrEmpty(user.Email))
                throw new InvalidOperationException("User not found or missing email in Firebase.");

            var claims = new Dictionary<string, object>(user.CustomClaims ?? new Dictionary<string, object>())
            {
                ["role"] = role
            };

            await _auth.SetCustomUserClaimsAsync(uid, claims);
            await _auth.RevokeRefreshTokensAsync(uid);

            await _userService.UpdateUserRoleInDbAsync(user.Email, role);
        }

        public async Task<string> GetUserRoleAsync(string uid)
        {
            var user = await _auth.GetUserAsync(uid);
            if (user.CustomClaims != null && user.CustomClaims.TryGetValue("role", out var role))
                return role?.ToString() ?? "consultant";

            return "consultant";
        }

        public async Task<List<EmployeeDto>> GetAllUsersWithRolesAsync()
        {
            var result = new List<EmployeeDto>();
            var allUsers = _auth.ListUsersAsync(null);

            await foreach (var user in allUsers)
            {
                var role = "consultant";
                if (user.CustomClaims != null && user.CustomClaims.TryGetValue("role", out var val))
                    role = val?.ToString() ?? "consultant";

                result.Add(new EmployeeDto
                {
                    Name = user.DisplayName ?? user.Email?.Split('@')[0] ?? "",
                    Email = user.Email ?? "",
                    Role = role
                });

                if (!string.IsNullOrEmpty(user.Email))
                {
                    await _userService.GetOrCreateUserAsync(user.Email);
                    await _userService.UpdateUserRoleInDbAsync(user.Email, role);
                }
            }
            return result;
        }
    }
}
