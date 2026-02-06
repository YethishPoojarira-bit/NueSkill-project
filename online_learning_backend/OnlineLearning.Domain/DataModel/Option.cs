using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class Option
{
    public Guid OptionId { get; set; }

    public Guid? QuestionId { get; set; }

    public string? OptionText { get; set; }

    public bool? IsCorrect { get; set; }

    public DateTime? CreatedAt { get; set; }

    public Guid? CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public string? OptionLabel { get; set; }

    public virtual Employee? CreatedByNavigation { get; set; }

    public virtual QuestionsMaster? Question { get; set; }

    public virtual Employee? UpdatedByNavigation { get; set; }
}
