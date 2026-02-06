using System;
using System.Text.Json.Serialization;

namespace OnlineLearning.Domain.Dto
{
    public class AssignmentDto
    {
        public Guid AssignmentId { get; set; }
        public string Title { get; set; } = string.Empty;
        public string? Type { get; set; }
        public string? Description { get; set; }
        public int? TimeLimitMinutes { get; set; }

        public Guid SkillId { get; set; }
        public string SkillName { get; set; } = string.Empty;

        [JsonPropertyName("practicesId")]
        public Guid PracticesId { get; set; }

        [JsonPropertyName("practiceName")]
        public string PracticeName { get; set; } = string.Empty;
    }
}
