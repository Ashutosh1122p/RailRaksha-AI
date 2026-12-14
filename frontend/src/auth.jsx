/* eslint-disable react-refresh/only-export-components */
import { createContext, useContext, useEffect, useState } from "react";
import { api, getToken, setToken } from "./services/api";

const Ctx = createContext(null);

export function AuthProvider({ children }) {
  // undefined = abhi check ho raha hai, null = logged out
  const [user, setUser] = useState(() => (getToken() ? undefined : null));

  useEffect(() => {
    const expired = () => setUser(null);
    window.addEventListener("auth-expired", expired);
    if (getToken()) api("/api/auth/me").then(setUser).catch(() => setUser(null));
    return () => window.removeEventListener("auth-expired", expired);
  }, []);

  async function login(username, password) {
    const r = await api("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    setToken(r.token);
    setUser({ username: r.username, role: r.role });
  }

  async function logout() {
    await api("/api/auth/logout", { method: "POST" }).catch(() => {});
    setToken(null);
    setUser(null);
  }

  // server bhi yahi check karta hai; yahan sirf button dikhane/chhupane ke liye
  const can = (role) => !!user && (user.role === "ADMIN" || user.role === role);

  return <Ctx.Provider value={{ user, login, logout, can }}>{children}</Ctx.Provider>;
}

export const useAuth = () => useContext(Ctx);
