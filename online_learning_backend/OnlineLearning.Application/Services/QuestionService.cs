using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Caching.Memory;
using OnlineLearning.Application.Interfaces;
using OnlineLearning.Domain.Dto;
using OnlineLearning.Infrastructure.Persistence;

namespace OnlineLearning.Application.Services
{
    public class QuestionService : IQuestionService
    {
        private readonly ApplicationDbContext _context;
        private readonly IMemoryCache _cache;

        public QuestionService(ApplicationDbContext context, IMemoryCache cache)
        {
            _context = context;
            _cache = cache;
        }

        public async Task<List<QuestionDto>> GetQuestionsByAssignmentAsync(Guid assignmentId)

        {

            if (_cache.TryGetValue($"Questions_Assignment_{assignmentId}", out List<QuestionDto> cached))

                return cached;


            var mappings = await _context.QuestionAssignmentMappings

                .AsNoTracking()

                .Where(m => m.AssignmentId == assignmentId)

                .Include(m => m.Question)

                    .ThenInclude(q => q.Option)

                .Include(m => m.Assignment)

                    .ThenInclude(a => a.Skill)

                .ToListAsync();


            var questions = mappings.Select(m => new QuestionDto

            {

                QuestionId = m.Question?.QuestionId ?? Guid.Empty,

                AssignmentId = m.AssignmentId ?? Guid.Empty,

                QuestionText = m.Question?.QuestionText ?? string.Empty,

                Type = m.Question?.QuestionType ?? string.Empty,

                DifficultyLevel = null,

                SkillId = m.Assignment?.Skill?.SkillId ?? Guid.Empty,

                SkillName = m.Assignment?.Skill?.Name ?? string.Empty,

                CreatedAt = m.Question?.CreatedAt,

                CreatedBy = m.Question?.CreatedBy,

                UpdatedAt = m.Question?.UpdatedAt,

                UpdatedBy = m.Question?.UpdatedBy,

                Options = m.Question != null &&

                          string.Equals(m.Question.QuestionType, "MCQ", StringComparison.OrdinalIgnoreCase)

                    ? m.Question.Option.Select(o => new OptionDto

                    {

                        OptionId = o.OptionId,

                        OptionText = o.OptionText ?? string.Empty,

                        IsCorrect = o.IsCorrect ?? false

                    }).ToList()

                    : new List<OptionDto>()

            })

            .DistinctBy(q => q.QuestionId) 

            .ToList();

            _cache.Set($"Questions_Assignment_{assignmentId}", questions, TimeSpan.FromMinutes(10));

            return questions;

        }

        public async Task<List<QuestionDto>> GetAllQuesAsync()

        {

            if (_cache.TryGetValue("All_Questions", out List<QuestionDto> cached))

                return cached;


            var mappings = await _context.QuestionAssignmentMappings

                .AsNoTracking()

                .Include(m => m.Question)

                    .ThenInclude(q => q.Option)

                .Include(m => m.Assignment)

                    .ThenInclude(a => a.Skill)

                .ToListAsync();


            var questions = mappings.Select(m => new QuestionDto

            {

                QuestionId = m.Question?.QuestionId ?? Guid.Empty,

                AssignmentId = m.AssignmentId ?? Guid.Empty,

                QuestionText = m.Question?.QuestionText ?? string.Empty,

                Type = m.Question?.QuestionType ?? string.Empty,

                DifficultyLevel = null,

                SkillId = m.Assignment?.Skill?.SkillId ?? Guid.Empty,

                SkillName = m.Assignment?.Skill?.Name ?? string.Empty,

                CreatedAt = m.Question?.CreatedAt,

                CreatedBy = m.Question?.CreatedBy,

                UpdatedAt = m.Question?.UpdatedAt,

                UpdatedBy = m.Question?.UpdatedBy,

                Options = m.Question != null &&

                          string.Equals(m.Question.QuestionType, "MCQ", StringComparison.OrdinalIgnoreCase)

                    ? m.Question.Option.Select(o => new OptionDto

                    {

                        OptionId = o.OptionId,

                        OptionText = o.OptionText ?? string.Empty,

                        IsCorrect = o.IsCorrect ?? false

                    }).ToList()

                    : new List<OptionDto>()

            })

            .DistinctBy(q => q.QuestionId)

            .ToList();

            _cache.Set("All_Questions", questions, TimeSpan.FromMinutes(10));

            return questions;

        }

    }

}

