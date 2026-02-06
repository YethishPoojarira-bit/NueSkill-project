using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.Application.Interfaces
{
    public interface ISkillService
    {
        Task<IEnumerable<Skill>> GetSkillsByPracticeAsync(Guid practiceId);
    }
}
