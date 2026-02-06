using System;
using System.Collections.Generic;

namespace OnlineLearning.Domain.Dto.Review
{
    public class QuestionResponseDto
    {
        public Guid QuestionId { get; set; }
        public string QuestionText { get; set; }
        public string QuestionType { get; set; }
        public string ResponseText { get; set; }
        public string GitHubURL { get; set; }
        public List<OptionResponseDto>? Options { get; set; }
        public decimal? MaxScore { get; set; }
    }
}
