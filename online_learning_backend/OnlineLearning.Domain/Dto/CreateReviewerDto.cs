using System.ComponentModel.DataAnnotations;

public class CreateReviewerDto
{
    [Required]
    public string Email { get; set; } = string.Empty;

    [Required]
    public Guid SkillId { get; set; }
}
