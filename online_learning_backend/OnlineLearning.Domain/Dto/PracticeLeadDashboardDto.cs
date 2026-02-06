namespace OnlineLearning.Domain.Dto
{
    public class PracticeLeadDashboardDto
    {
        public int TotalAssignments { get; set; }
        public double ReviewedPercentage { get; set; }
        public int TotalSkills { get; set; }

        public List<StatusCountDto> StatusData { get; set; } = new();
    }

    public class StatusCountDto
    {
        public string Status { get; set; } = string.Empty;

        public int Count { get; set; }
    }
}
