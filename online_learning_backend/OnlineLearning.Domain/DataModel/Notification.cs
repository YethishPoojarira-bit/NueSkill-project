using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class Notification
{
    public Guid NotificationId { get; set; }

    public Guid EmployeeId { get; set; }

    public string Message { get; set; } = null!;

    public string? Type { get; set; }

    public DateTime CreatedAt { get; set; }

    public Guid CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public Guid? SubmissionId { get; set; }

    public virtual Employee Employee { get; set; } = null!;

    public virtual AssignmentSubmission? Submission { get; set; }
}
