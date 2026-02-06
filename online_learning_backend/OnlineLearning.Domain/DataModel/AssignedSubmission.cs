using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class AssignedSubmission
{
    public Guid AssignedSubmissionId { get; set; }

    public Guid SubmissionId { get; set; }

    public Guid AssignmentReviewerId { get; set; }

    public virtual AssignmentReviewer AssignmentReviewer { get; set; } = null!;

    public virtual AssignmentSubmission Submission { get; set; } = null!;
}
