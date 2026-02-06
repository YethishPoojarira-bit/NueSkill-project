namespace OnlineLearning.Domain.Dto
{
    public class ReviewerDto
    {
        public Guid ReviewerId { get; set; }
        public string Name { get; set; } = string.Empty;
        public string Skill { get; set; } = string.Empty;
        public int AssignedCount { get; set; }
    }
}