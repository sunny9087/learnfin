// src/context/AuthContext.jsx
import { createContext, useContext, useEffect, useState, useCallback } from "react";
import api from "../lib/api"; // axios instance

const TOKEN_KEY = "learnfin_token";
const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  // lazy initialize token from localStorage
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY) || "");
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!token);
  const [error, setError] = useState(null);

  // helper to persist token & configure axios header
  const applyToken = useCallback((t) => {
    if (t) {
      localStorage.setItem(TOKEN_KEY, t);
      api.defaults.headers.common.Authorization = `Bearer ${t}`;
      setToken(t);
    } else {
      localStorage.removeItem(TOKEN_KEY);
      delete api.defaults.headers.common.Authorization;
      setToken("");
    }
  }, []);

  // bootstrap: if token exists, fetch /auth/me
  useEffect(() => {
    let cancelled = false;

    async function bootstrap() {
      if (!token) {
        // ensure axios header cleared
        applyToken("");
        setLoading(false);
        return;
      }

      setLoading(true);
      try {
        // ensure axios has token header before calling
        api.defaults.headers.common.Authorization = `Bearer ${token}`;
        const resp = await api.get("/auth/me");
        if (!cancelled) {
          setUser(resp.data || null);
          setError(null);
        }
      } catch (err) {
        // token invalid or network error -> clear auth
        if (!cancelled) {
          console.warn("Auth bootstrap failed:", err?.message || err);
          applyToken("");
          setUser(null);
          setError(err);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    bootstrap();
    return () => {
      cancelled = true;
    };
  }, [token, applyToken]);

  // login(email,password) -> stores token and loads user
  const login = useCallback(async (email, password) => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.post("/auth/login", { email, password });
      const t = res.data?.access_token || res.data?.token || "";
      if (!t) throw new Error("No token returned from login");
      // persist token & set header
      applyToken(t);

      // fetch user profile
      const me = await api.get("/auth/me");
      setUser(me.data || null);
      return me.data || null;
    } catch (err) {
      // bubble error to caller too
      setError(err);
      // make sure token isn't left in broken state
      applyToken("");
      throw err;
    } finally {
      setLoading(false);
    }
  }, [applyToken]);

  // register(payload) -> returns server response. Doesn't auto-login by default.
  const register = useCallback(async (payload) => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.post("/auth/register", payload);
      return res.data;
    } catch (err) {
      setError(err);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const logout = useCallback(() => {
    applyToken("");
    setUser(null);
    setError(null);
  }, [applyToken]);

  return (
    <AuthContext.Provider
      value={{
        token,
        user,
        loading,
        error,
        isAuthenticated: !!token,
        login,
        register,
        logout,
        setUser, // exposed for advanced uses (optimistic updates)
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
