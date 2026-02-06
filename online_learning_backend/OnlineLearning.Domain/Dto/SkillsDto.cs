namespace OnlineLearning.Domain.Dto
{
    public class SkillsDto
    {
        public Guid SkillId { get; set; }
        public string Name { get; set; } = string.Empty;
        public string? Level { get; set; }
    }
}
