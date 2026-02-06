const AUTH_API_BASE_URL = import.meta.env.VITE_AUTH_API_BASE_URL;

export async function loginWithToken(token: string) {
  const response = await fetch(`${AUTH_API_BASE_URL}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token }),
  });

  if (!response.ok) {
    throw new Error(`Auth verification failed: ${response.statusText}`);
  }

  const data = await response.json();

  return data;
}
