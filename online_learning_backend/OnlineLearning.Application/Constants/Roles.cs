namespace OnlineLearning.Domain.Constants
{
    public static class Roles
    {
        public const string Consultant = "consultant";
        public const string Sme = "sme";
        public const string Lead = "lead";
        public const string Admin = "admin";

        public static readonly HashSet<string> AllRoles = new()
        {
            Consultant,
            Sme,
            Lead,
            Admin
        };
    }
}
