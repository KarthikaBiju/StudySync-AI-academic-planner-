import React, { createContext, useContext, useEffect, useState } from 'react';
import { authApi } from '../api/client';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [profile, setProfile] = useState(null);
  const [preferences, setPreferences] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('studysync_token');
    if (token) {
      authApi.me()
        .then((res) => {
          setUser(res.data.user);
          setProfile(res.data.profile);
          setPreferences(res.data.preferences);
        })
        .catch(() => {
          localStorage.removeItem('studysync_token');
          setUser(null);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email, password) => {
    const res = await authApi.login({ email, password });
    localStorage.setItem('studysync_token', res.data.token);
    setUser(res.data.user);
    setProfile(res.data.profile);
    setPreferences(res.data.preferences);
    return res.data;
  };

  const register = async (formData) => {
    const res = await authApi.register(formData);
    localStorage.setItem('studysync_token', res.data.token);
    setUser(res.data.user);
    setProfile(res.data.profile);
    setPreferences(res.data.preferences);
    return res.data;
  };

  const logout = () => {
    localStorage.removeItem('studysync_token');
    setUser(null);
    setProfile(null);
    setPreferences(null);
    window.location.href = '/auth';
  };

  const refreshProfile = async () => {
    try {
      const res = await authApi.me();
      setUser(res.data.user);
      setProfile(res.data.profile);
      setPreferences(res.data.preferences);
    } catch (e) {
      console.error('Error refreshing profile:', e);
    }
  };

  return (
    <AuthContext.Provider value={{
      user,
      profile,
      preferences,
      loading,
      isAuthenticated: !!user,
      login,
      register,
      logout,
      refreshProfile,
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
