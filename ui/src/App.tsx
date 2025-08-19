import Header from './components/Header';
import PropertyListings from './components/PropertyListings';
import ContactSection from './components/ContactSection';
import { AuthProvider } from './contexts/AuthContext';

function App() {
  return (
    <AuthProvider>
      <div className="min-h-screen bg-white">
        <Header />
        <main>
          <PropertyListings />
          <ContactSection />
        </main>
      </div>
    </AuthProvider>
  );
}

export default App;
