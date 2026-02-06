using Microsoft.EntityFrameworkCore;
using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.Infrastructure.Interfaces
{
    public interface IApplicationDbContext
    {
        DbSet<Employee> Employees { get; }
        Task<int> SaveChangesAsync(CancellationToken cancellationToken);
    }
}
