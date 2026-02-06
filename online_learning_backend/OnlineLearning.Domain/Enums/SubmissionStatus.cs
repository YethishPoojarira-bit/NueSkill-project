using System.ComponentModel.DataAnnotations;

namespace OnlineLearning.Domain.Enums
{
    public enum SubmissionStatus

    {
        [Display(Name = "Ready for Review")]
        ReadyforReview = 1,
        [Display(Name = "In Review")]
        InReview = 2,

        [Display(Name = "Reviewed")]
        Reviewed = 3
    }
}
