namespace OnlineLearning.Domain.Dto
{
    public class AuthRequestDto
    {
        public string? Token { get; set; }
    }

    public class AuthRegisterDto
    {
        public string? Token { get; set; }
        public string? FirstName { get; set; }
        public string? LastName { get; set; }
        public string? Email { get; set; }
    }
}
