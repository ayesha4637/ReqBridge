import {
  createContext,
  useContext,
  useState,
  type ReactNode,
} from "react";

import api from "../services/api";
import type { AuthUser, LoginResponse } from "../types";

interface AuthContextType {
  user: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

function decodeUser(token: string): AuthUser {
  const parts = token.split(".");

  if (parts.length !== 3) {
    throw new Error("Invalid authentication token.");
  }

  const base64 = parts[1]
    .replace(/-/g, "+")
    .replace(/_/g, "/");

  const padded = base64.padEnd(
    Math.ceil(base64.length / 4) * 4,
    "="
  );

  const binary = atob(padded);

  const bytes = Uint8Array.from(
    binary,
    (character) => character.charCodeAt(0)
  );

  const payload = JSON.parse(
    new TextDecoder().decode(bytes)
  );

  if (payload.exp && payload.exp * 1000 <= Date.now()) {
    throw new Error("Your session has expired. Please log in again.");
  }

  const role = payload.role;

  if (
    !["client", "administrator", "business_analyst"].includes(role)
  ) {
    throw new Error("Your account has an unsupported role.");
  }

  if (!payload.sub) {
    throw new Error("Authentication token has no user ID.");
  }

  return {
    id: payload.sub,
    full_name:
      role === "client"
        ? "Client"
        : role === "administrator"
          ? "Administrator"
          : "Business Analyst",
    email: "",
    role,
  };
}

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [user, setUser] = useState<AuthUser | null>(() => {
    const token = localStorage.getItem("reqbridge_token");

    if (!token) return null;

    try {
      return decodeUser(token);
    } catch {
      localStorage.removeItem("reqbridge_token");
      return null;
    }
  });

  const [loading] = useState(false);

  async function login(email: string, password: string) {
    const { data } = await api.post<LoginResponse>(
      "/auth/login",
      {
        email,
        password,
      }
    );

    const decoded = decodeUser(data.access_token);

    localStorage.setItem(
      "reqbridge_token",
      data.access_token
    );

    setUser(decoded);
  }

  async function register(
    name: string,
    email: string,
    password: string
  ) {
    await api.post("/auth/register", {
      full_name: name,
      email,
      password,
    });

    await login(email, password);
  }

  function logout() {
    localStorage.removeItem("reqbridge_token");
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;
}
