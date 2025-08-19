import { useState, useEffect } from 'react';
import { Agent } from '../types';
import { apiService } from '../services/api';
import { Phone, Mail } from 'lucide-react';

// Fallback agent data when API is not available
const fallbackAgents: Agent[] = [
  {
    id: '1',
    name: 'Sarah Johnson',
    email: 'sarah@instabroker.com',
    phone: '(555) 123-4567',
    image: 'https://images.pexels.com/photos/1130626/pexels-photo-1130626.jpeg?auto=compress&cs=tinysrgb&w=400',
    specialization: 'Luxury Homes',
    experience: 8
  },
  {
    id: '2',
    name: 'Michael Chen',
    email: 'michael@instabroker.com',
    phone: '(555) 234-5678',
    image: 'https://images.pexels.com/photos/2379004/pexels-photo-2379004.jpeg?auto=compress&cs=tinysrgb&w=400',
    specialization: 'Commercial Properties',
    experience: 12
  },
  {
    id: '3',
    name: 'Emily Rodriguez',
    email: 'emily@instabroker.com',
    phone: '(555) 345-6789',
    image: 'https://images.pexels.com/photos/774909/pexels-photo-774909.jpeg?auto=compress&cs=tinysrgb&w=400',
    specialization: 'First-Time Buyers',
    experience: 6
  }
];

const ContactSection = () => {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadAgents();
  }, []);

  const loadAgents = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiService.fetchAgents();
      setAgents(data);
    } catch (err) {
      console.log('API not available, using fallback data');
      // Use fallback data when API is not available
      setAgents(fallbackAgents);
    } finally {
      setLoading(false);
    }
  };

  const handleCall = (phone: string) => {
    window.location.href = `tel:${phone}`;
  };

  const handleEmail = (email: string, name: string) => {
    const subject = encodeURIComponent('Real Estate Inquiry - InstaBroker');
    const body = encodeURIComponent(
      `Hi ${name},\n\nI am interested in your real estate services. Please contact me at your earliest convenience.\n\nBest regards`
    );
    window.location.href = `mailto:${email}?subject=${subject}&body=${body}`;
  };

  if (loading) {
    return (
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-center items-center h-32">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        </div>
      </section>
    );
  }

  if (error) {
    return (
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <p className="text-red-600 mb-4">{error}</p>
            <button 
              onClick={loadAgents}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Try Again
            </button>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section id="contact" className="py-16 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">Contact Our Team</h2>
          <p className="text-lg text-gray-600">Get in touch with our experienced real estate professionals</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {agents.map((agent) => (
            <div key={agent.id} className="bg-gray-50 rounded-lg p-6 text-center">
              <img
                src={agent.image}
                alt={agent.name}
                className="w-24 h-24 rounded-full mx-auto mb-4 object-cover"
              />
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{agent.name}</h3>
              <p className="text-blue-600 font-medium mb-1">{agent.specialization}</p>
              <p className="text-sm text-gray-600 mb-4">{agent.experience} years experience</p>
              
              <div className="space-y-2">
                <div className="flex space-x-2">
                  <button
                    onClick={() => handleCall(agent.phone)}
                    className="flex-1 bg-blue-600 text-white px-3 py-2 rounded hover:bg-blue-700 transition-colors flex items-center justify-center"
                  >
                    <Phone className="h-4 w-4 mr-1" />
                    Call
                  </button>
                  <button
                    onClick={() => handleEmail(agent.email, agent.name)}
                    className="flex-1 bg-gray-200 text-gray-700 px-3 py-2 rounded hover:bg-gray-300 transition-colors flex items-center justify-center"
                  >
                    <Mail className="h-4 w-4 mr-1" />
                    Email
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default ContactSection;
