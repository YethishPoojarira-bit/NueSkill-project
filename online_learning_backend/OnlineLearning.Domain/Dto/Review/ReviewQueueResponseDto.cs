using System.Collections.Generic;

namespace OnlineLearning.Domain.Dto.Review
{
    public class ReviewQueueResponseDto
    {
        public List<ReviewQueueDto> Data { get; set; }
        public int TotalCount { get; set; }
        public int TotalPages { get; set; }
        public int CurrentPage { get; set; }
    }
}