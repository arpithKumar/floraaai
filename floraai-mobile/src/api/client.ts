import axios from "axios";

import { API_BASE_URL } from "./config";
import { tokenStorage } from "./token-storage";

interface AuthResponse {
  accessToken: string;
  refreshToken: string;
  expiresInSeconds: number;
}

export const apiClient = axios.create({ baseURL: API_BASE_URL });

apiClient.interceptors.request.use(async (config) => {
  const accessToken = await tokenStorage.getAccessToken();
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }
  return config;
});

let refreshPromise: Promise<string | null> | null = null;

// Deliberately a plain axios call, not apiClient — routing this through
// apiClient would mean the interceptor below (which calls this on a 401)
// could recurse into itself.
async function refreshAccessToken(): Promise<string | null> {
  const refreshToken = await tokenStorage.getRefreshToken();
  if (!refreshToken) return null;

  try {
    const { data } = await axios.post<AuthResponse>(
      `${API_BASE_URL}/api/v1/auth/refresh`,
      {
        refreshToken,
      },
    );
    await tokenStorage.setTokens(data.accessToken, data.refreshToken);
    return data.accessToken;
  } catch {
    await tokenStorage.clearTokens();
    return null;
  }
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status !== 401 || originalRequest._retry) {
      return Promise.reject(error);
    }
    originalRequest._retry = true;

    // Coalesce concurrent refresh attempts into one request, so several
    // simultaneous 401s (e.g. a screen firing multiple requests at once)
    // don't each race to refresh independently.
    if (!refreshPromise) {
      refreshPromise = refreshAccessToken().finally(() => {
        refreshPromise = null;
      });
    }

    const newAccessToken = await refreshPromise;
    if (!newAccessToken) {
      // Refresh token is dead too — nothing left to do but log out.
      // Dynamic import avoids a circular dependency with the auth store,
      // which itself imports from this file.
      const { useAuthStore } = await import("@/stores/auth-store");
      useAuthStore.getState().logout();
      return Promise.reject(error);
    }

    originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
    return apiClient(originalRequest);
  },
);
