using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class Assignment
{
    public Guid AssignmentId { get; set; }

    public Guid? SkillId { get; set; }

    public string? Title { get; set; }

    public string? Description { get; set; }

    public string? Type { get; set; }

    public int? TimeLimitMinutes { get; set; }

    public Guid? AssignmentReviewer { get; set; }

    public DateTime? CreatedAt { get; set; }

    public Guid? CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public virtual Employee? AssignmentReviewerNavigation { get; set; }

    public virtual ICollection<AssignmentSubmission> AssignmentSubmissions { get; set; } = new List<AssignmentSubmission>();

    public virtual Employee? CreatedByNavigation { get; set; }

    public virtual ICollection<QuestionAssignmentMapping> QuestionAssignmentMappings { get; set; } = new List<QuestionAssignmentMapping>();

    public virtual Skill? Skill { get; set; }

    public virtual Employee? UpdatedByNavigation { get; set; }
}
