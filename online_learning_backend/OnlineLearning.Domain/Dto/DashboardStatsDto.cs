namespace OnlineLearning.Domain.Dto
{
    public class DashboardStatsDto
    {
        public int TotalSubmissions { get; set; }
        public int ReadyForReview { get; set; }
        public int InReview { get; set; }
        public int Completed { get; set; }
    }
}
