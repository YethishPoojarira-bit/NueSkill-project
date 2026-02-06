import httpx
from shared.config import DOTNET_BACKEND_URL


class DotNetClient:
    """
    Client for calling the .NET backend API.
    """

    def __init__(self):
        self.base_url = DOTNET_BACKEND_URL  

    async def get_assessment(self, submission_id: str, employee_id: str):
        """
        Calls the actual .NET endpoint:

        GET /api/v1/grade/summary?submissionId=&employeeId=&api-version=1
        """

        url = f"{self.base_url}/api/v1/grade/summary"
        params = {
            "submissionId": submission_id,
            "employeeId": employee_id,
            "api-version": "1"
        }

        print("👉 Calling .NET API:", url, params)

        try:
            
            async with httpx.AsyncClient(verify=False) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print("❌ .NET API ERROR:", e)
            return None


# shared instance
dotnet_client = DotNetClient()
