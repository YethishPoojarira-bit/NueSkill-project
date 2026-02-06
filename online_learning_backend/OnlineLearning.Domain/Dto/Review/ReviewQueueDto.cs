using System;
using OnlineLearning.Domain.Enums;

namespace OnlineLearning.Domain.Dto.Review
{
    public class ReviewQueueDto
    {
        public Guid SubmissionId { get; set; }
        public string CandidateName { get; set; }
        public string AssignmentTitle { get; set; }
        public DateTime SubmittedAt { get; set; }
        public SubmissionStatus Status { get; set; }
        public Guid? SubmittedBy { get; set; }
    }
}