import { apiClient } from "./client";
import { tokenStorage } from "./token-storage";

interface AuthResponse {
  accessToken: string;
  refreshToken: string;
  expiresInSeconds: number;
}

export async function registerUser(
  email: string,
  password: string,
): Promise<void> {
  const { data } = await apiClient.post<AuthResponse>("/api/v1/auth/register", {
    email,
    password,
  });
  await tokenStorage.setTokens(data.accessToken, data.refreshToken);
}

export async function loginUser(
  email: string,
  password: string,
): Promise<void> {
  const { data } = await apiClient.post<AuthResponse>("/api/v1/auth/login", {
    email,
    password,
  });
  await tokenStorage.setTokens(data.accessToken, data.refreshToken);
}
