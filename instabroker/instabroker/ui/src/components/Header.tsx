import { useState } from 'react';
import { Home, Phone, Mail, User, LogOut, Crown } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import LoginModal from './LoginModal';
import RegisterModal from './RegisterModal';

const Header = () => {
  const [showLoginModal, setShowLoginModal] = useState(false);
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const { user, logout, isPremium } = useAuth();

  return (
    <header className="bg-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center py-6">
          <div className="flex items-center">
            <Home className="h-8 w-8 text-blue-600 mr-2" />
            <h1 className="text-2xl font-bold text-gray-900">InstaBroker</h1>
          </div>
          
          <nav className="hidden md:flex space-x-8">
            <a href="#" className="text-gray-700 hover:text-blue-600 transition-colors">
              Home
            </a>
            <a href="#properties" className="text-gray-700 hover:text-blue-600 transition-colors">
              Properties
            </a>
            <a href="#agents" className="text-gray-700 hover:text-blue-600 transition-colors">
              Agents
            </a>
            <a href="#contact" className="text-gray-700 hover:text-blue-600 transition-colors">
              Contact
            </a>
          </nav>
          
          <div className="flex items-center space-x-4">
            <a href="tel:+1234567890" className="flex items-center text-gray-700 hover:text-blue-600">
              <Phone className="h-4 w-4 mr-1" />
              <span className="hidden sm:inline">(555) 123-4567</span>
            </a>
            <a href="mailto:info@instabroker.com" className="flex items-center text-gray-700 hover:text-blue-600">
              <Mail className="h-4 w-4 mr-1" />
              <span className="hidden sm:inline">Contact</span>
            </a>
            
            {user ? (
              <div className="flex items-center space-x-3">
                <div className="flex items-center space-x-2">
                  <User className="h-4 w-4 text-gray-700" />
                  <span className="text-sm text-gray-700">{user.name}</span>
                  {isPremium && (
                    <div title="Premium Member">
                      <Crown className="h-4 w-4 text-yellow-500" />
                    </div>
                  )}
                </div>
                <button
                  onClick={logout}
                  className="flex items-center text-gray-700 hover:text-red-600 transition-colors"
                >
                  <LogOut className="h-4 w-4" />
                </button>
              </div>
            ) : (
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => setShowLoginModal(true)}
                  className="bg-white text-blue-600 border border-blue-600 px-4 py-2 rounded hover:bg-blue-50 transition-colors"
                >
                  Login
                </button>
                <button
                  onClick={() => setShowRegisterModal(true)}
                  className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition-colors"
                >
                  Register
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      <LoginModal 
        isOpen={showLoginModal}
        onClose={() => setShowLoginModal(false)}
        onSwitchToRegister={() => {
          setShowLoginModal(false);
          setShowRegisterModal(true);
        }}
      />
      
      <RegisterModal 
        isOpen={showRegisterModal}
        onClose={() => setShowRegisterModal(false)}
        onSuccess={() => {
          // Registration successful, you might want to show login modal or auto-login
          setShowRegisterModal(false);
          setShowLoginModal(true);
        }}
        onSwitchToLogin={() => {
          setShowRegisterModal(false);
          setShowLoginModal(true);
        }}
      />
    </header>
  );
};

export default Header;
