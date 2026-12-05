import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api, getToken, request, setToken, setUnauthorizedHandler } from "./api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(getToken()));

  const logout = useCallback(() => {
    setToken(null);
    setUser(null);
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(logout);
  }, [logout]);

  useEffect(() => {
    if (!getToken()) return;
    api
      .get("/auth/me")
      .then(setUser)
      .catch(() => setToken(null))
      .finally(() => setLoading(false));
  }, []);

  const login = useCallback(async (email, password) => {
    const data = await request("/auth/login", {
      method: "POST",
      form: { username: email, password },
      auth: false,
    });
    setToken(data.access_token);
    const me = await api.get("/auth/me");
    setUser(me);
    return me;
  }, []);

  const register = useCallback(
    async (payload) => {
      await request("/auth/register", { method: "POST", body: payload, auth: false });
      return login(payload.email, payload.password);
    },
    [login]
  );

  const value = useMemo(() => ({ user, loading, login, register, logout }), [user, loading, login, register, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}