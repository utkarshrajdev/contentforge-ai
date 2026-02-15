import React, { useState, useEffect } from 'react';
import { Toaster, toast } from 'react-hot-toast';
import Header from './components/Header';
import Hero from './components/Hero';
import ServiceGrid from './components/ServiceGrid';
import ContentGenerator from './components/ContentGenerator';
import OutputDisplay from './components/OutputDisplay';
import PricingSection from './components/PricingSection';
import StatsSection from './components/StatsSection';
import Footer from './components/Footer';
import LoadingOverlay from './components/LoadingOverlay';
import { generateContent, getContentTypes } from './services/api';
import './App.css';

function App() {
  const [selectedService, setSelectedService] = useState('');
  const [generatedContent, setGeneratedContent] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [contentTypes, setContentTypes] = useState([]);

  useEffect(() => {
    fetchContentTypes();
  }, []);

  const fetchContentTypes = async () => {
    try {
      const types = await getContentTypes();
      setContentTypes(types.content_types);
    } catch (error) {
      console.error('Error fetching content types:', error);
    }
  };

  const handleServiceSelect = (serviceId) => {
    setSelectedService(serviceId);
    // Scroll to generator
    document.querySelector('.generator-section')?.scrollIntoView({ 
      behavior: 'smooth',
      block: 'nearest'
    });
  };

  const handleGenerate = async (formData) => {
    setIsLoading(true);
    try {
      const result = await generateContent(formData);
      setGeneratedContent(result);
      toast.success('Content generated successfully!');
      
      // Scroll to output
      setTimeout(() => {
        document.querySelector('.output-section')?.scrollIntoView({ 
          behavior: 'smooth',
          block: 'nearest'
        });
      }, 100);
    } catch (error) {
      toast.error(error.message || 'Failed to generate content');
      console.error('Generation error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app">
      <Toaster 
        position="bottom-right"
        toastOptions={{
          duration: 3000,
          style: {
            background: '#1a1a1a',
            color: '#f5f5f5',
            border: '2px solid #00ff88',
            fontFamily: "'Space Mono', monospace",
          },
        }}
      />
      
      <Header />
      
      <main>
        <Hero />
        
        <ServiceGrid 
          services={contentTypes}
          selectedService={selectedService}
          onServiceSelect={handleServiceSelect}
        />
        
        <div className="generator-section">
          <ContentGenerator 
            selectedService={selectedService}
            onGenerate={handleGenerate}
            contentTypes={contentTypes}
          />
        </div>
        
        {generatedContent && (
          <div className="output-section">
            <OutputDisplay content={generatedContent} />
          </div>
        )}
        
        <PricingSection />
        
        <StatsSection />
      </main>
      
      <Footer />
      
      <LoadingOverlay isVisible={isLoading} />
    </div>
  );
}

export default App;
