import { create } from "zustand";

import { loginUser, registerUser } from "@/api/auth";
import { tokenStorage } from "@/api/token-storage";

type AuthStatus = "checking" | "authenticated" | "unauthenticated";

interface AuthState {
  status: AuthStatus;
  error: string | null;
  bootstrap: () => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  status: "checking",
  error: null,

  // Only checks whether a token exists, not whether it's still valid —
  // access tokens are short-lived (15 min) by design, so on app launch
  // it may well be expired. That's fine: the first real API call will
  // get a 401 and the client's interceptor already handles refreshing
  // it automatically. No need to duplicate that logic here.
  bootstrap: async () => {
    const accessToken = await tokenStorage.getAccessToken();
    set({ status: accessToken ? "authenticated" : "unauthenticated" });
  },

  login: async (email, password) => {
    set({ error: null });
    try {
      await loginUser(email, password);
      set({ status: "authenticated" });
    } catch (err) {
      set({ error: "Invalid email or password" });
      throw err;
    }
  },

  register: async (email, password) => {
    set({ error: null });
    try {
      await registerUser(email, password);
      set({ status: "authenticated" });
    } catch (err) {
      set({
        error: "Could not create account — email may already be registered",
      });
      throw err;
    }
  },

  logout: () => {
    tokenStorage.clearTokens();
    set({ status: "unauthenticated" });
  },
}));
