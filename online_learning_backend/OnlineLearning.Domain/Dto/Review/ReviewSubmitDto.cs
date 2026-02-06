using System;
using System.Collections.Generic;
using OnlineLearning.Domain.Enums;

namespace OnlineLearning.Domain.Dto.Review
{
    public class ReviewSubmitDto
    {
        public Guid SubmissionId { get; set; }
        public List<QuestionReviewDto>? Reviews { get; set; }
        public SubmissionStatus Status { get; set; }
    }
}
