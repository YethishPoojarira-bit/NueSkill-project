namespace OnlineLearning.Domain.Dto.GradingSummary
{
    public class GradingQuestionReviewDto
    {
        public Guid QuestionId { get; set; }
        public string QuestionText { get; set; }
        public string QuestionType { get; set; }
        public List<OptionDto>? Options { get; set; } = new();
        public string? SelectedAnswer { get; set; }

        public Guid? SelectedOptionId { get; set; }
        public Guid? CorrectOptionId { get; set; }

        public bool? IsCorrect { get; set; }
        public decimal? MarksObtained { get; set; }
        public string? Feedback { get; set; }
        public decimal MaxScore { get; set; }
    }
}
