import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';

const Landing = () => {
  const navigate = useNavigate();
  const [activeFeature, setActiveFeature] = useState(0);

  const features = [
    {
      title: 'AI Wellness Companion',
      description: 'Chat with an empathetic AI that understands your mental health journey'
    },
    {
      title: 'Safe Community',
      description: 'Share hope notes anonymously in a toxicity-free, supportive space'
    },
    {
      title: 'Micro-Learning',
      description: 'Transform any topic into engaging flashcards for mindful learning'
    },
    {
      title: 'Mindful Habits',
      description: 'Build wellness routines with breathing exercises and positive quotes'
    }
  ];

  return (
    <div className="min-h-screen bg-background">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="max-w-7xl mx-auto px-6 py-24">
          <div className="text-center space-y-8">
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-gray-900">
              Your Digital <span className="text-[#4A7C59]">Sanctuary</span>
            </h1>
            <p className="text-base sm:text-lg max-w-2xl mx-auto leading-relaxed text-gray-600">
              Break free from toxic digital habits. MindEase helps you cultivate mindful screen time,
              emotional wellness, and meaningful connections.
            </p>
            <div className="flex gap-4 justify-center pt-4 flex-col sm:flex-row">
              <Button
                data-testid="get-started-btn"
                size="lg"
                className="screenshot-btn rounded-full px-8 py-6 text-lg font-medium"
                onClick={() => navigate('/auth')}
              >
                Get Started
              </Button>
              <Button
                data-testid="learn-more-btn"
                size="lg"
                variant="outline"
                className="screenshot-outline-btn rounded-full px-8 py-6 text-lg font-medium"
                onClick={() => document.getElementById('features').scrollIntoView({ behavior: 'smooth' })}
              >
                Learn More
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-24 px-6" style={{backgroundColor: '#ecfdf5'}}>
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl sm:text-4xl font-bold text-center mb-16 text-gray-900">
            Everything You Need for Digital Wellness
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => (
              <div
                key={index}
                data-testid={`feature-card-${index}`}
                className="screenshot-card rounded-2xl p-6 transition-all duration-300 hover:shadow-md hover:-translate-y-1"
              >
                <h3 className="text-xl font-semibold mb-2 text-gray-900">{feature.title}</h3>
                <p className="text-sm text-gray-600 leading-relaxed">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-section">
        <div className="max-w-4xl mx-auto px-6 py-24 text-center space-y-6">
          <h2 className="text-3xl sm:text-4xl font-bold text-gray-900">
            Ready to Transform Your Digital Life?
          </h2>
          <p className="text-lg text-gray-600">
            Join thousands finding peace and balance in their online journey.
          </p>
          <Button
            data-testid="cta-signup-btn"
            size="lg"
            className="screenshot-btn rounded-full px-12 py-6 text-lg font-medium"
            onClick={() => navigate('/auth')}
          >
            Start Your Journey
          </Button>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-6 border-t border-gray-200">
        <div className="max-w-7xl mx-auto text-center text-sm text-gray-500">
          <p>&copy; 2025 MindEase. Your sanctuary for digital wellness.</p>
        </div>
      </footer>
    </div>
  );
};

export default Landing;