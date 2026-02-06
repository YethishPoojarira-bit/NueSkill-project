using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.Application.Services
{
    public class PracticeService : IPracticeService
    {
        private readonly Infrastructure.Persistence.ApplicationDbContext _context;
        public PracticeService(Infrastructure.Persistence.ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<IEnumerable<Practice>> GetAllPracticesAsync()
        {
            return await _context.Practices.ToListAsync();
        }
    }
}
