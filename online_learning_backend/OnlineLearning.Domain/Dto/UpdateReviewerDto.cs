using System;
using System.ComponentModel.DataAnnotations;

namespace OnlineLearning.Domain.Dto
{
    public class UpdateReviewerDto
    {
        [Required(ErrorMessage = "SubmissionId is required.")]
        public Guid SubmissionId { get; set; }

        [Required(ErrorMessage = "ReviewerId is required.")]
        public Guid ReviewerId { get; set; }
    }
}