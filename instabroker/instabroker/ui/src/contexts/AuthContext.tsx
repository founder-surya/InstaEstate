import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { apiService } from '../services/api';

export interface User {
  id: string;
  name: string;
  email: string;
  membershipType: 'free' | 'premium';
}

interface AuthContextType {
  user: User | null;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => void;
  isPremium: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Mock users for demo
const mockUsers: { [key: string]: { password: string; user: User } } = {
  'premium@test.com': {
    password: 'premium123',
    user: {
      id: '1',
      name: 'Premium User',
      email: 'premium@test.com',
      membershipType: 'premium'
    }
  },
  'free@test.com': {
    password: 'free123',
    user: {
      id: '2',
      name: 'Free User',
      email: 'free@test.com',
      membershipType: 'free'
    }
  }
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider = ({ children }: AuthProviderProps) => {
  const [user, setUser] = useState<User | null>(null);

  const login = async (email: string, password: string): Promise<boolean> => {
    try {
      const response = await apiService.login(email, password);
      if (response.user) {
        setUser(response.user);
        localStorage.setItem('instabroker_user', JSON.stringify(response.user));
        return true;
      }
      return false;
    } catch (error) {
      // Fallback to mock users for demo
      const userAccount = mockUsers[email];
      if (userAccount && userAccount.password === password) {
        setUser(userAccount.user);
        localStorage.setItem('instabroker_user', JSON.stringify(userAccount.user));
        return true;
      }
      return false;
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('instabroker_user');
  };

  // Check localStorage on mount
  useEffect(() => {
    const storedUser = localStorage.getItem('instabroker_user');
    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }
  }, []);

  const isPremium = user?.membershipType === 'premium';

  return (
    <AuthContext.Provider value={{ user, login, logout, isPremium }}>
      {children}
    </AuthContext.Provider>
  );
};
