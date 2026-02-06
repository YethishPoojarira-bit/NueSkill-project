

using OnlineLearning.Domain.Dto.GradingSummary;

public class GradingSummaryReviewDto
    {
        public Guid SubmissionId { get; set; }
        public Guid EmployeeId { get; set; }
        public string EmployeeName { get; set; }
        public string AssignmentTitle { get; set; }

        public List<GradingQuestionReviewDto> QuestionReviews { get; set; } = new();
        public List<OptionDto> Options { get; set; }
   

    }

    

    
