using System;
using System.Collections.Generic;

namespace OnlineLearning.Domain.Dto.Review
{
    public class QuestionReviewDto
    {
        public Guid QuestionId { get; set; }
        public string? QuestionText { get; set; }
        public string? QuestionType { get; set; }
        public string? SelectedOption { get; set; }
        public bool? IsCorrect { get; set; }
        public List<OptionDto>? Options { get; set; } = new List<OptionDto>();
        public decimal? Score { get; set; }
        public string Feedback { get; set; }
    }
}
