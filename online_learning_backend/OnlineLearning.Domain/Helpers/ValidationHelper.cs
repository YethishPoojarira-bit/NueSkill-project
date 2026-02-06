using System.Text.RegularExpressions;

namespace OnlineLearning.Domain.Helpers
{
    public static class ValidationHelper
    {
        
        public static bool IsValidGitHubUrl(string url)
        {
            if (string.IsNullOrWhiteSpace(url))
                return false;

            var pattern = @"^https:\/\/(www\.)?github\.com\/[A-Za-z0-9_.-]+(\/[A-Za-z0-9_.-]+)*\/?$";
            return Regex.IsMatch(url, pattern);
        }

      
        public static bool IsValidUrl(string url)
        {
            return Uri.TryCreate(url, UriKind.Absolute, out var uriResult)
                && (uriResult.Scheme == Uri.UriSchemeHttp || uriResult.Scheme == Uri.UriSchemeHttps);
        }
    }
}
