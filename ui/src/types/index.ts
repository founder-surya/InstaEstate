export interface Property {
  id: string;
  title: string;
  price: number;
  location: string;
  bedrooms: number;
  bathrooms: number;
  area: number;
  type: 'house' | 'apartment' | 'condo' | 'townhouse';
  status: 'for-sale' | 'for-rent' | 'sold';
  images: string[];
  description: string;
  features: string[];
  agent: Agent;
  yearBuilt: number;
  parking: number;
  instagramVideo?: {
    url: string;
    title: string;
    thumbnail: string;
    account: string;
  };
}

export interface Agent {
  id: string;
  name: string;
  email: string;
  phone: string;
  image: string;
  specialization: string;
  experience: number;
}

export interface SearchFilters {
  type?: string;
  status?: string;
  minPrice?: number;
  maxPrice?: number;
  bedrooms?: number;
  bathrooms?: number;
  location?: string;
}
