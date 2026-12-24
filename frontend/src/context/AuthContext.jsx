import { createContext, useContext, useEffect, useState } from "react";
import api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [business, setBusiness] = useState(null);
  const [loading, setLoading] = useState(true);

  const refreshProfile = async () => {
    const res = await api.get("/auth/me");
    setUser(res.data.user);
    setBusiness(res.data.business);
    return res.data;
  };

  useEffect(() => {
    const token = localStorage.getItem("voicereach_token");
    if (!token) {
      setLoading(false);
      return;
    }
    refreshProfile()
      .catch(() => {
        localStorage.removeItem("voicereach_token");
        localStorage.removeItem("voicereach_refresh_token");
        setUser(null);
        setBusiness(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const login = async (email, password) => {
    const res = await api.post("/auth/login", { email, password });
    localStorage.setItem("voicereach_token", res.data.access_token);
    if (res.data.refresh_token) {
      localStorage.setItem("voicereach_refresh_token", res.data.refresh_token);
    }
    setUser(res.data.user);
    setBusiness(res.data.business);
    return res.data;
  };

  const register = async (payload) => {
    const res = await api.post("/auth/register", payload);
    localStorage.setItem("voicereach_token", res.data.access_token);
    if (res.data.refresh_token) {
      localStorage.setItem("voicereach_refresh_token", res.data.refresh_token);
    }
    setUser(res.data.user);
    setBusiness(res.data.business);
    return res.data;
  };

  const logout = async () => {
    try {
      await api.post("/auth/logout");
    } catch {
      // Clear local session even if server token already expired
    } finally {
      localStorage.removeItem("voicereach_token");
      localStorage.removeItem("voicereach_refresh_token");
      setUser(null);
      setBusiness(null);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        business,
        loading,
        login,
        register,
        logout,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside an AuthProvider");
  }
  return ctx;
}
