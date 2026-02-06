namespace OnlineLearning.Domain.Dto
{
    public class AssignReviewerDto
    {
        public Guid SubmissionId { get; set; }
        public Guid ReviewerId { get; set; }
    }
}
