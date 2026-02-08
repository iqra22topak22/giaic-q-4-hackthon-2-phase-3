// frontend/contexts/AuthContext.tsx
'use client';

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { UserSession } from '../lib/types';
import { jwtDecode } from 'jwt-decode';

interface AuthContextType {
  userSession: UserSession | null;
  login: (token: string, userId?: string) => void;
  logout: () => void;
  setMockUser: (userId: string) => void;
  signup: (email: string, password: string) => Promise<boolean>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [userSession, setUserSession] = useState<UserSession | null>(null);

  useEffect(() => {
    // Check if user is already logged in on initial load
    const token = localStorage.getItem('jwt_token');
    const userId = localStorage.getItem('user_id');

    if (token) {
      try {
        // Decode the JWT to get the user ID
        const decodedToken: any = jwtDecode(token);
        const userIdFromToken = decodedToken.sub; // 'sub' is the subject claim, usually the user ID

        const session: UserSession = {
          userId: userIdFromToken,
          token,
          expiresAt: new Date(decodedToken.exp * 1000), // Convert Unix timestamp to JS Date
          isAuthenticated: true,
        };
        setUserSession(session);
      } catch (error) {
        console.error('Error decoding token:', error);
        // If there's an error decoding the token, clear it
        localStorage.removeItem('jwt_token');
        localStorage.removeItem('user_id');
        localStorage.removeItem('token_expires_at');
      }
    } else if (userId && process.env.NODE_ENV === 'development') {
      // In development, allow mock user without token
      if (userId === 'mock-user-id') {
        const session: UserSession = {
          userId,
          token: '', // No token for mock user
          expiresAt: new Date(Date.now() + 24 * 60 * 60 * 1000), // Expires in 24 hours
          isAuthenticated: true,
        };
        setUserSession(session);
      }
    }
  }, []);

  const login = (token: string, userId?: string) => {
    try {
      // Decode the JWT to get the user ID if not provided
      let actualUserId = userId;
      if (!actualUserId && token) {
        const decodedToken: any = jwtDecode(token);
        actualUserId = decodedToken.sub; // 'sub' is the subject claim, usually the user ID
      }

      // Get expiration time from the token
      let expiresAt: Date;
      if (token) {
        const decodedToken: any = jwtDecode(token);
        expiresAt = new Date(decodedToken.exp * 1000); // Convert Unix timestamp to JS Date
      } else {
        expiresAt = new Date(Date.now() + 24 * 60 * 60 * 1000); // Expires in 24 hours for mock users
      }

      const session: UserSession = {
        userId: actualUserId || '',
        token,
        expiresAt,
        isAuthenticated: true,
      };

      // Store in localStorage
      if (token) {
        localStorage.setItem('jwt_token', token);
      }
      if (actualUserId) {
        localStorage.setItem('user_id', actualUserId);
      }
      localStorage.setItem('token_expires_at', expiresAt.toISOString());

      setUserSession(session);
    } catch (error) {
      console.error('Error during login:', error);
      throw new Error('Invalid token');
    }
  };

  const logout = () => {
    // Clear from localStorage
    localStorage.removeItem('jwt_token');
    localStorage.removeItem('user_id');
    localStorage.removeItem('token_expires_at');

    setUserSession({
      userId: '',
      token: '',
      expiresAt: new Date(),
      isAuthenticated: false,
    });
  };

  const setMockUser = (userId: string) => {
    if (process.env.NODE_ENV === 'development') {
      // Set up a mock user for development
      const session: UserSession = {
        userId,
        token: '', // No token for mock user
        expiresAt: new Date(Date.now() + 24 * 60 * 60 * 1000), // Expires in 24 hours
        isAuthenticated: true,
      };

      localStorage.setItem('user_id', userId);
      setUserSession(session);
    }
  };

  const signup = async (email: string, password: string): Promise<boolean> => {
    try {
      // This would typically call an API endpoint
      // For now, we'll just return true to simulate success
      return true;
    } catch (error) {
      console.error('Signup error:', error);
      return false;
    }
  };

  return (
    <AuthContext.Provider value={{ userSession, login, logout, setMockUser, signup }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};