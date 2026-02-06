using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class Employee
{
    public Guid EmployeeId { get; set; }

    public string? Email { get; set; }

    public string? Name { get; set; }

    public string? Role { get; set; }

    public virtual ICollection<Assignment> AssignmentAssignmentReviewerNavigations { get; set; } = new List<Assignment>();

    public virtual ICollection<Assignment> AssignmentCreatedByNavigations { get; set; } = new List<Assignment>();

    public virtual ICollection<AssignmentReviewer> AssignmentReviewerCreatedByNavigations { get; set; } = new List<AssignmentReviewer>();

    public virtual ICollection<AssignmentReviewer> AssignmentReviewerReviewers { get; set; } = new List<AssignmentReviewer>();

    public virtual ICollection<AssignmentReviewer> AssignmentReviewerUpdatedByNavigations { get; set; } = new List<AssignmentReviewer>();

    public virtual ICollection<AssignmentSubmission> AssignmentSubmissions { get; set; } = new List<AssignmentSubmission>();

    public virtual ICollection<Assignment> AssignmentUpdatedByNavigations { get; set; } = new List<Assignment>();

    public virtual ICollection<Notification> Notifications { get; set; } = new List<Notification>();

    public virtual ICollection<Option> OptionCreatedByNavigations { get; set; } = new List<Option>();

    public virtual ICollection<Option> OptionUpdatedByNavigations { get; set; } = new List<Option>();

    public virtual ICollection<Practice> PracticeCreatedByNavigations { get; set; } = new List<Practice>();

    public virtual ICollection<Practice> PracticeUpdatedByNavigations { get; set; } = new List<Practice>();

    public virtual ICollection<QuestionAssignmentMapping> QuestionAssignmentMappingCreatedByNavigations { get; set; } = new List<QuestionAssignmentMapping>();

    public virtual ICollection<QuestionAssignmentMapping> QuestionAssignmentMappingUpdatedByNavigations { get; set; } = new List<QuestionAssignmentMapping>();

    public virtual ICollection<QuestionsMaster> QuestionsMasterCreatedByNavigations { get; set; } = new List<QuestionsMaster>();

    public virtual ICollection<QuestionsMaster> QuestionsMasterUpdatedByNavigations { get; set; } = new List<QuestionsMaster>();

    public virtual ICollection<Response> ResponseCreatedByNavigations { get; set; } = new List<Response>();

    public virtual ICollection<ResponseReview> ResponseReviewCreatedByNavigations { get; set; } = new List<ResponseReview>();

    public virtual ICollection<ResponseReview> ResponseReviewReviewers { get; set; } = new List<ResponseReview>();

    public virtual ICollection<ResponseReview> ResponseReviewUpdatedByNavigations { get; set; } = new List<ResponseReview>();

    public virtual ICollection<Response> ResponseUpdatedByNavigations { get; set; } = new List<Response>();

    public virtual ICollection<Skill> SkillAssignedSmes { get; set; } = new List<Skill>();

    public virtual ICollection<Skill> SkillCreatedByNavigations { get; set; } = new List<Skill>();

    public virtual ICollection<Skill> SkillUpdatedByNavigations { get; set; } = new List<Skill>();
}
