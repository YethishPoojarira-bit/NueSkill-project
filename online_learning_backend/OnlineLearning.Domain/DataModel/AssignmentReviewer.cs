using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class AssignmentReviewer
{
    public Guid AssignmentReviewerId { get; set; }

    public Guid? SkillId { get; set; }

    public Guid? ReviewerId { get; set; }

    public DateTime? CreatedAt { get; set; }

    public Guid? CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public virtual ICollection<AssignedSubmission> AssignedSubmissions { get; set; } = new List<AssignedSubmission>();

    public virtual Employee? CreatedByNavigation { get; set; }

    public virtual Employee? Reviewer { get; set; }

    public virtual Skill? Skill { get; set; }

    public virtual Employee? UpdatedByNavigation { get; set; }
}
