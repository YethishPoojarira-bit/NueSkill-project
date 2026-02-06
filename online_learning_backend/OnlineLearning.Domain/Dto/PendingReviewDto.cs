using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace OnlineLearning.Domain.Dto
{
    public class PendingReviewDto
    {
        public Guid SubmissionId { get; set; }
        public EmployeeDto? Consultant { get; set; }
        public AssignmentDto? Assignment { get; set; }
        public string? Status { get; set; }
        public DateTime? SubmittedAt { get; set; }
        public string? Priority { get; set; }
        public string? TimeAgo { get; set; }
    }
}
