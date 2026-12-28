import { createContext, useContext, useEffect, useState } from "react";
import { api, tokenStore } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadUser = async () => {
    if (!tokenStore.getAccess()) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const profile = await api.me();
      setUser(profile);
    } catch {
      tokenStore.clear();
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUser();
  }, []);

  const login = async (email, password) => {
    const data = await api.login({ email, password });
    tokenStore.set(data.access_token, data.refresh_token);
    setUser(data.user || (await api.me()));
    return data;
  };

  const register = async (name, email, password) => {
    await api.register({ name, email, password });
    return login(email, password);
  };

  const logout = async () => {
    const refresh = tokenStore.getRefresh();
    try {
      await api.logout(refresh);
    } catch {
      // Ignore network errors on logout
    } finally {
      tokenStore.clear();
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        isAdmin: user?.role === "admin",
        login,
        register,
        logout,
        refreshUser: loadUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
