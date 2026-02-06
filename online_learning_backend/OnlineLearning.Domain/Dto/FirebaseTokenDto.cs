using System.Collections.Generic;

namespace OnlineLearning.Domain.Dto
{
    public class FirebaseTokenDto
    {
        public string Uid { get; set; } = string.Empty;
        public string Email { get; set; } = string.Empty;
        public IReadOnlyDictionary<string, object>? Claims { get; set; }
    }
}
