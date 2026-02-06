using System.ComponentModel.DataAnnotations;
using OnlineLearning.Domain.Enums;
using OnlineLearning.Domain.Enums;

namespace OnlineLearning.Domain.Dto
{
    public class CreateSubmissionDto
    {
       
        [Required]
        public Guid AssignmentId { get; set; }

     

        [Required]
        public Guid EmployeeId { get; set; }

        [Required(ErrorMessage = "EmployeeName is required")]   
        public string EmployeeName { get; set; } = string.Empty;

        public SubmissionStatus Status { get; set; } = SubmissionStatus.ReadyforReview;

        [Required(ErrorMessage = "EmployeeName is required")]   
     

   

       

    
       

       
        public List<ResponseDto> Responses { get; set; } = new();
    }

    public class ResponseDto
    {
       
        [Required]
        public Guid QuestionId { get; set; }


        public int? SelectedOption { get; set; }


        public string? ResponseText { get; set; }

        [Url(ErrorMessage = "GitHubUrl must be a valid URL")]
        public string? GitHubUrl { get; set; }


        public string? Notes { get; set; }
    }

   
}
