using Microsoft.EntityFrameworkCore;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Infrastructure.Persistence;

namespace OnlineLearning.Application.Services
{
    public class AssignmentService : IAssignmentService
    {
        private readonly ApplicationDbContext _context;

        public AssignmentService(ApplicationDbContext context)
        {
            _context = context;
        }

        public async Task<List<AssignmentDto>> GetAllAssignmentsAsync()
        {
            return await (from a in _context.Assignments
                          join s in _context.Skills on a.SkillId equals s.SkillId
                          join p in _context.Practices on s.PracticeId equals p.PracticeId
                          select new AssignmentDto
                          {
                              AssignmentId = a.AssignmentId,
                              Title = a.Title,
                              Type = a.Type,
                              Description = a.Description,
                              TimeLimitMinutes = a.TimeLimitMinutes,
                              SkillId = s.SkillId,
                              SkillName = s.Name,
                              PracticesId = p.PracticeId,
                              PracticeName = p.Name
                          }).Distinct().ToListAsync();
        }

        public async Task<AssignmentDto?> GetAssignmentByIdAsync(Guid id)
        {
            return await (from a in _context.Assignments
                          join s in _context.Skills on a.SkillId equals s.SkillId
                          join p in _context.Practices on s.PracticeId equals p.PracticeId
                          where a.AssignmentId == id
                          select new AssignmentDto
                          {
                              AssignmentId = a.AssignmentId,
                              Title = a.Title,
                              Type = a.Type,
                              Description = a.Description,
                              TimeLimitMinutes = a.TimeLimitMinutes,
                              SkillId = s.SkillId,
                              SkillName = s.Name,
                              PracticesId = p.PracticeId,
                              PracticeName = p.Name
                          }).FirstOrDefaultAsync();
        }

        public async Task<List<AssignmentDto>> GetAssignmentsBySkillAsync(Guid skillId)
        {
            return await (from a in _context.Assignments
                          join s in _context.Skills on a.SkillId equals s.SkillId
                          join p in _context.Practices on s.PracticeId equals p.PracticeId
                          where s.SkillId == skillId
                          select new AssignmentDto
                          {
                              AssignmentId = a.AssignmentId,
                              Title = a.Title,
                              Type = a.Type,
                              Description = a.Description,
                              TimeLimitMinutes = a.TimeLimitMinutes,
                              SkillId = s.SkillId,
                              SkillName = s.Name,
                              PracticesId = p.PracticeId,
                              PracticeName = p.Name
                          }).Distinct().ToListAsync();
        }

        public async Task<List<AssignmentDto>> GetAssignmentsByPracticeAsync(Guid practicesId)
        {
            return await (from a in _context.Assignments
                          join s in _context.Skills on a.SkillId equals s.SkillId
                          join p in _context.Practices on s.PracticeId equals p.PracticeId
                          where p.PracticeId == practicesId
                          select new AssignmentDto
                          {
                              AssignmentId = a.AssignmentId,
                              Title = a.Title,
                              Type = a.Type,
                              Description = a.Description,
                              TimeLimitMinutes = a.TimeLimitMinutes,
                              SkillId = s.SkillId,
                              SkillName = s.Name,
                              PracticesId = p.PracticeId,
                              PracticeName = p.Name
                          }).Distinct().ToListAsync();
        }

        public async Task<List<AssignmentDto>> GetAssignmentsByPracticeAndSkillAsync(Guid practicesId, Guid skillId)
        {
            return await (from a in _context.Assignments
                          join s in _context.Skills on a.SkillId equals s.SkillId
                          join p in _context.Practices on s.PracticeId equals p.PracticeId
                          where p.PracticeId == practicesId && s.SkillId == skillId
                          select new AssignmentDto
                          {
                              AssignmentId = a.AssignmentId,
                              Title = a.Title,
                              Type = a.Type,
                              Description = a.Description,
                              TimeLimitMinutes = a.TimeLimitMinutes,
                              SkillId = s.SkillId,
                              SkillName = s.Name,
                              PracticesId = p.PracticeId,
                              PracticeName = p.Name
                          }).Distinct().ToListAsync();
        }
    }
}
