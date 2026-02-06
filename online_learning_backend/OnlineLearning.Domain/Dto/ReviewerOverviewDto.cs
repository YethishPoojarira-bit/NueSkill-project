namespace OnlineLearning.Domain.Dto
{
    public class ReviewerOverviewDto
    {
        public string ConsultantName { get; set; } = string.Empty;
        public string AssignmentTitle { get; set; } = string.Empty;
        public string Type { get; set; } = string.Empty;
        public DateTime? DateSubmitted { get; set; }
        public string Reviewer { get; set; } = string.Empty;
        public string Status { get; set; } = string.Empty;

        public Guid SubmissionId { get; set; }

    }
}
