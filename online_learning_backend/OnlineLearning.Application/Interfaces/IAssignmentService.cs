using OnlineLearning.Domain.Dto;

namespace OnlineLearning.Application.Interfaces
{
    public interface IAssignmentService
    {
        Task<List<AssignmentDto>> GetAllAssignmentsAsync();
        Task<AssignmentDto?> GetAssignmentByIdAsync(Guid id);
        Task<List<AssignmentDto>> GetAssignmentsBySkillAsync(Guid skillId);
        Task<List<AssignmentDto>> GetAssignmentsByPracticeAsync(Guid practicesId);
        Task<List<AssignmentDto>> GetAssignmentsByPracticeAndSkillAsync(Guid practicesId, Guid skillId);
    }
}
