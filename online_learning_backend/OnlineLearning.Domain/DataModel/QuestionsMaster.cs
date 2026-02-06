using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class QuestionsMaster
{
    public Guid QuestionId { get; set; }

    public string? QuestionText { get; set; }

    public string? QuestionType { get; set; }

    public string? NotesText { get; set; }

    public DateTime? CreatedAt { get; set; }

    public Guid? CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public decimal? MaxScore { get; set; }

    public virtual Employee? CreatedByNavigation { get; set; }

    public virtual ICollection<Option> Option { get; set; } = new List<Option>();

    public virtual ICollection<QuestionAssignmentMapping> QuestionAssignmentMappings { get; set; } = new List<QuestionAssignmentMapping>();

    public virtual ICollection<Response> Responses { get; set; } = new List<Response>();

    public virtual Employee? UpdatedByNavigation { get; set; }
}
