using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace OnlineLearning.Domain.Dto.GradingSummary
{
    public class GradingOptionDto
    {
        public Guid OptionId { get; set; }
        public string OptionText { get; set; }

        public bool IsSelected { get; set; }

        public bool IsCorrect { get; set; }
    }
}
