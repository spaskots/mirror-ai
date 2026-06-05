import React, {
  useState,
  createContext,
  useEffect,
  useContext,
} from "react";

import { login as apiLogin, register as apiRegister } from "../api/auth";

export const AuthUserContext = createContext(null);

export const AuthUserProvider = ({ children }) => {
  // čitamo iz localStorage ako postoji
  const [auth, setAuth] = useState(() => {
    const stored = localStorage.getItem("mirror_auth");
    return stored ? JSON.parse(stored) : null; // { email, accessToken, tokenType }
  });

  // svaki put kad se auth promeni, upiši/obriši iz localStorage
  useEffect(() => {
    if (auth) {
      localStorage.setItem("mirror_auth", JSON.stringify(auth));
    } else {
      localStorage.removeItem("mirror_auth");
    }
  }, [auth]);

  // LOGIN
  const loginUser = async (email, password) => {
    const data = await apiLogin(email, password); // { access_token, token_type }
    const newAuth = {
      email,
      accessToken: data.access_token,
      tokenType: data.token_type,
    };
    setAuth(newAuth);
    return newAuth;
  };

  // REGISTER → prvo register, onda automatski login sa istim kredencijalima
  const registerUser = async (email, password) => {
    await apiRegister(email, password); // { id, email } ignorišemo za sad
    const newAuth = await loginUser(email, password);
    return newAuth;
  };

  // LOGOUT
  const logoutUser = () => {
    setAuth(null);
  };

  const value = {
    auth,
    isAuthenticated: !!auth,
    loginUser,
    registerUser,
    logoutUser,
  };

  return (
    <AuthUserContext.Provider value={value}>
      {children}
    </AuthUserContext.Provider>
  );
};

// helper hook da ne pišeš useContext svaki put
export const useAuthUser = () => useContext(AuthUserContext);
