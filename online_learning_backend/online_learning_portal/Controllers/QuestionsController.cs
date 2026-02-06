using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OnlineLearning.Application.Interfaces;

namespace OnlineLearning.API.Controllers.v1
{
    [ApiController]
    [ApiVersion("1.0")]
    [Route("api/v1/questions")]
    public class QuestionsController : ControllerBase
    {
        private readonly IQuestionService _questionService;

        public QuestionsController(IQuestionService questionService)
        {
            _questionService = questionService;
        }

        [HttpGet]
        public async Task<IActionResult> GetAllQuestions([FromQuery] Guid? assignmentId)
        {
            if (assignmentId.HasValue)
            {
                var questions = await _questionService.GetQuestionsByAssignmentAsync(assignmentId.Value);
                if (questions == null || !questions.Any())
                    return NotFound($"No questions found for assignment {assignmentId}.");
                return Ok(questions);
            }

            var allQuestions = await _questionService.GetAllQuesAsync();
            if (allQuestions == null || !allQuestions.Any())
                return NotFound("No questions found.");

            return Ok(allQuestions);
        }
    }
}
