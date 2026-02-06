using System.ComponentModel.DataAnnotations;


namespace OnlineLearning.Domain.Dto
{
   
        public class LoginRequest
        {
               [Required(ErrorMessage = "Email is required")]
               [EmailAddress(ErrorMessage = "Invalid email format")]
                public string Email { get; set; } = string.Empty;
        }

        public class TokenRequest
        {
                [Required(ErrorMessage = "Token is required")]
                 public string Token { get; set; } = string.Empty;
        }
    }


