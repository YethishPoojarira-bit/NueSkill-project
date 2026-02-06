using OnlineLearning.Domain.Dto;
using OnlineLearning.Domain.Enums;

namespace OnlineLearning.Application.Interfaces
{
    public interface ISubmissionService
    {
        Task<IEnumerable<SubmissionDto>> GetSubmissionsByEmployee(Guid employeeId);
        Task<Guid> CreateSubmissionAsync(CreateSubmissionDto dto);
        Task<IEnumerable<SubmissionDto>> GetSubmissionsByStatusAsync(SubmissionStatus? status = null);
    }
}
