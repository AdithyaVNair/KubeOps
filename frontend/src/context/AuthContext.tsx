import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { apiClient } from '../api/client';
import { UserProfile } from '../types/api';

interface AuthContextType {
  user: UserProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(() => {
    const saved = localStorage.getItem('kubeops_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    const token = localStorage.getItem('kubeops_access_token');
    if (!token) {
      setIsLoading(false);
      return;
    }

    apiClient
      .get<UserProfile>('/accounts/me/')
      .then((res) => {
        setUser(res.data);
        localStorage.setItem('kubeops_user', JSON.stringify(res.data));
      })
      .catch(() => {
        setUser(null);
      })
      .finally(() => {
        setIsLoading(false);
      });
  }, []);

  const login = async (username: string, password: string) => {
    const res = await apiClient.post<{
      access: string;
      refresh: string;
      user: UserProfile;
    }>('/accounts/login/', { username, password });

    localStorage.setItem('kubeops_access_token', res.data.access);
    localStorage.setItem('kubeops_refresh_token', res.data.refresh);
    localStorage.setItem('kubeops_user', JSON.stringify(res.data.user));
    setUser(res.data.user);
  };

  const logout = () => {
    localStorage.removeItem('kubeops_access_token');
    localStorage.removeItem('kubeops_refresh_token');
    localStorage.removeItem('kubeops_user');
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: Boolean(user),
        isLoading,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
};
