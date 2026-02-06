namespace OnlineLearning.Domain.Dto
{
    public class QuestionDto
    {
        public Guid QuestionId { get; set; }
        public Guid AssignmentId { get; set; } 
        public string QuestionText { get; set; } = string.Empty;
        public string Type { get; set; } = string.Empty;
        public string? DifficultyLevel { get; set; }
        public Guid SkillId { get; set; }
        public string SkillName { get; set; } = string.Empty;
        public DateTime? CreatedAt { get; set; }
        public Guid? CreatedBy { get; set; }
        public DateTime? UpdatedAt { get; set; }
        public Guid? UpdatedBy { get; set; }

        public List<OptionDto> Options { get; set; } = new(); 
    }
}


