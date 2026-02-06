using OnlineLearning.Domain.Dto.Review;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace OnlineLearning.Domain.Dto
{
    public class SubmissionReviewDetailsDto
    {
        public Guid SubmissionId { get; set; }
        public EmployeeDto? Consultant { get; set; }
        public AssignmentDto? Assignment { get; set; }
        public DateTime? SubmittedAt { get; set; }
        public List<QuestionReviewDto>? Questions { get; set; }
    }
}
