using Microsoft.EntityFrameworkCore;
using OnlineLearning.Infrastructure.Persistence;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Application.Services;

namespace online_learning_portal.Extensions
{
    public static class ServiceExtension
    {
        public static IServiceCollection AddInfrastructure(this IServiceCollection services, IConfiguration configuration)
        {
            services.AddDbContext<ApplicationDbContext>(options =>
                options.UseSqlServer(configuration.GetConnectionString("DefaultConnection")));

            return services;
        }

        public static IServiceCollection AddApplication(this IServiceCollection services)
        {
            services.AddScoped<IFirebaseAuthService, FirebaseAuthService>();
            services.AddScoped<IUserService, UserService>();
            return services;
        }
    }
}
