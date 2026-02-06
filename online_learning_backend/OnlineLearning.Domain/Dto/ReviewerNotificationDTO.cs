namespace OnlineLearning.Domain.Dto
{
    public class ReviewerNotificationDto
    {
        public Guid NotificationId { get; set; }
        public Guid EmployeeId { get; set; }
        public string Message { get; set; } = null!;
        public string Type { get; set; } = null!;
        public DateTime CreatedAt { get; set; }
        public Guid? SubmissionId { get; set; }
    }
}
