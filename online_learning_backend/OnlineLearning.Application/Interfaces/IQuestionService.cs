using OnlineLearning.Domain.Dto;

namespace OnlineLearning.Application.Interfaces
{
    public interface IQuestionService
    {
        Task<List<QuestionDto>> GetAllQuesAsync();
        Task<List<QuestionDto>> GetQuestionsByAssignmentAsync(Guid assignmentId);
    }
}
