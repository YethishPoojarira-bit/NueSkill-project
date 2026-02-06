using System;
using OnlineLearning.Domain.Enums;

namespace OnlineLearning.Domain.Dto.Review
{
    public class ReviewQueueRequestDto
    {
        public int Page { get; set; } = 1;
        public int Limit { get; set; } = 5;
        public string? Search { get; set; }
        public Guid? PracticeId { get; set; }
        public Guid? SkillId { get; set; }
        public SubmissionStatus? Status { get; set; }
    }
}