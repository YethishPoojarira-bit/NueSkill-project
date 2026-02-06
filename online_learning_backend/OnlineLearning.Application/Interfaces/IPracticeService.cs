using OnlineLearning.Infrastructure.Models;

namespace OnlineLearning.Application.Interfaces
{
    public interface IPracticeService
    {

        Task<IEnumerable<Practice>> GetAllPracticesAsync();
    }
}