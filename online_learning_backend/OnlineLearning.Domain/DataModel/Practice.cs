using System;
using System.Collections.Generic;

namespace OnlineLearning.Infrastructure.Models;

public partial class Practice
{
    public Guid PracticeId { get; set; }

    public string? Name { get; set; }

    public DateTime? CreatedAt { get; set; }

    public Guid? CreatedBy { get; set; }

    public DateTime? UpdatedAt { get; set; }

    public Guid? UpdatedBy { get; set; }

    public virtual Employee? CreatedByNavigation { get; set; }

    public virtual ICollection<Skill> Skills { get; set; } = new List<Skill>();

    public virtual Employee? UpdatedByNavigation { get; set; }
}
