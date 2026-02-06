using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class AssignmentSubmission
{
    public Guid SubmissionId { get; set; }

    public Guid? AssignmentId { get; set; }

    public Guid? SubmittedBy { get; set; }

    public string Status { get; set; } = null!;

    public DateTime? SubmittedAt { get; set; }

    public virtual ICollection<AssignedSubmission> AssignedSubmissions { get; set; } = new List<AssignedSubmission>();

    public virtual Assignment? Assignment { get; set; }

    public virtual ICollection<Response> Responses { get; set; } = new List<Response>();

    public virtual Employee? SubmittedByNavigation { get; set; }
}
