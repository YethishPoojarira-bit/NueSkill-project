using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class Skill
{
    public Guid SkillId { get; set; }

    public Guid? PracticeId { get; set; }

    public string? Name { get; set; }

    public DateTime? CreatedAt { get; set; }

    public Guid? CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public Guid? AssignedSmeid { get; set; }

    public virtual Employee? AssignedSme { get; set; }

    public virtual ICollection<AssignmentReviewer> AssignmentReviewers { get; set; } = new List<AssignmentReviewer>();

    public virtual ICollection<Assignment> Assignments { get; set; } = new List<Assignment>();

    public virtual Employee? CreatedByNavigation { get; set; }

    public virtual Practice? Practice { get; set; }

    public virtual Employee? UpdatedByNavigation { get; set; }
}
