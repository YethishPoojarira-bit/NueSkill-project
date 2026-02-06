using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class Response
{
    public Guid ResponseId { get; set; }

    public Guid? SubmissionId { get; set; }

    public Guid? QuestionId { get; set; }

    public int? SelectedOption { get; set; }

    public bool? IsCorrect { get; set; }

    public string? ResponseText { get; set; }

    public string? GitHubUrl { get; set; }

    public string? Notes { get; set; }

    public decimal? Score { get; set; }

    public DateTime? CreatedAt { get; set; }

    public Guid? CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public virtual Employee? CreatedByNavigation { get; set; }

    public virtual QuestionsMaster? Question { get; set; }

    public virtual ICollection<ResponseReview> ResponseReviews { get; set; } = new List<ResponseReview>();

    public virtual AssignmentSubmission? Submission { get; set; }

    public virtual Employee? UpdatedByNavigation { get; set; }
}
