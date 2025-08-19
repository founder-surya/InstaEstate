import { Property, Agent, SearchFilters } from '../types';

const API_BASE_URL = '/api';

class ApiService {
  async fetchProperties(filters?: SearchFilters): Promise<Property[]> {
    const params = new URLSearchParams();
    
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          params.append(key === 'minPrice' ? 'min_price' : key === 'maxPrice' ? 'max_price' : key, String(value));
        }
      });
    }
    
    const url = `${API_BASE_URL}/properties${params.toString() ? `?${params.toString()}` : ''}`;
    const response = await fetch(url);
    
    if (!response.ok) {
      throw new Error('Failed to fetch properties');
    }
    
    return response.json();
  }

  async fetchProperty(id: string): Promise<Property> {
    const response = await fetch(`${API_BASE_URL}/properties/${id}`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch property');
    }
    
    return response.json();
  }

  async fetchAgents(): Promise<Agent[]> {
    const response = await fetch(`${API_BASE_URL}/agents`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch agents');
    }
    
    return response.json();
  }

  async fetchAgent(id: string): Promise<Agent> {
    const response = await fetch(`${API_BASE_URL}/agents/${id}`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch agent');
    }
    
    return response.json();
  }

  async login(email: string, password: string): Promise<any> {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Login failed');
    }

    return response.json();
  }

  async register(name: string, email: string, password: string, membershipType: string): Promise<any> {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ name, email, password, membershipType }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Registration failed');
    }

    return response.json();
  }
}

export const apiService = new ApiService();
