using OnlineLearning.Domain.Enums;

namespace OnlineLearning.Domain.Dto
{
    public class SubmissionDto
    {
        public string Title { get; set; } = string.Empty;
        public string Type { get; set; } = string.Empty;
        public Guid SubmittedBy { get; set; }
        public DateTime SubmittedAt { get; set; }
        public SubmissionStatus Status { get; set; }
        public Guid SubmissionId { get; set; }
    }
}