using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.Application.Services
{
    public class SkillService : ISkillService
    {
        private readonly Infrastructure.Persistence.ApplicationDbContext _context;

        public SkillService(Infrastructure.Persistence.ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<IEnumerable<Skill>> GetSkillsByPracticeAsync(Guid practiceId)
        {
            return await _context.Skills
                .Where(s => s.PracticeId == practiceId)
                .ToListAsync();
        }
    }
}
