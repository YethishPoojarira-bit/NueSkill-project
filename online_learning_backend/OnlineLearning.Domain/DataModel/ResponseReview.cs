using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class ResponseReview
{
    public Guid ResponseReviewId { get; set; }

    public Guid? ResponseId { get; set; }

    public Guid? ReviewerId { get; set; }

    public decimal? Score { get; set; }

    public string? Feedback { get; set; }

    public DateTime? ReviewedAt { get; set; }

    public DateTime? CreatedAt { get; set; }

    public Guid? CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public virtual Employee? CreatedByNavigation { get; set; }

    public virtual Response? Response { get; set; }

    public virtual Employee? Reviewer { get; set; }

    public virtual Employee? UpdatedByNavigation { get; set; }
}
