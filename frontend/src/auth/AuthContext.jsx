import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api, getToken, setToken, setUnauthorizedHandler } from "../services/api.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(Boolean(getToken()));

  const signOut = useCallback(() => {
    setToken(null);
    setUser(null);
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(signOut);
    if (!getToken()) return;
    api.me().then((r) => setUser(r.user)).catch(signOut).finally(() => setChecking(false));
  }, [signOut]);

  const finish = (session) => {
    setToken(session.token);
    setUser(session.user);
  };
  const value = useMemo(
    () => ({
      user,
      checking,
      signOut,
      signIn: async (email, password) => finish(await api.login(email, password)),
      register: async (name, email, password) => finish(await api.register(name, email, password)),
    }),
    [user, checking, signOut],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);