using System.Collections.Generic;

namespace OnlineLearning.Domain.Dto.Review
{
    public class ReviewDetailsDto
    {
        public string AssignmentTitle { get; set; }
        public string CandidateName { get; set; }
        public List<QuestionResponseDto> Questions { get; set; }
    }
}
