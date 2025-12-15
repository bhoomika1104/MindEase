import React from 'react';
import { Clock, Heart, AlertTriangle, Flame } from 'lucide-react';

const Dashboard = () => {
  const stats = [
    {
      title: 'Screen Time',
      value: 0,
      description: 'From extension data',
      icon: Clock,
      color: 'text-blue-500'
    },
    {
      title: 'Positive Interactions',
      value: 0,
      description: 'Community & wellness',
      icon: Heart,
      color: 'text-green-500'
    },
    {
      title: 'Toxic Content Blocked',
      value: 0,
      description: 'Protected browsing',
      icon: AlertTriangle,
      color: 'text-orange-500'
    },
    {
      title: 'Learning Streak',
      value: 0,
      description: 'Keep it going!',
      icon: Flame,
      color: 'text-yellow-500'
    }
  ];

  return (
    <div data-testid="dashboard-page" className="min-h-screen" style={{backgroundColor: '#ecfdf5'}}>
      <div className="py-8 px-6">
        <div className="space-y-2 mb-8">
          <h1 className="text-4xl font-bold text-gray-900 tracking-tight">Dashboard</h1>
          <p className="text-gray-600">Your wellness journey at a glance</p>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-2 gap-6 mb-8">
          {stats.map((stat, index) => {
            const Icon = stat.icon;
            return (
              <div
                key={index}
                data-testid={`stat-card-${index}`}
                className="screenshot-card rounded-2xl p-6 transition-all duration-300 hover:shadow-md hover:-translate-y-1"
              >
                <div className="flex items-center justify-between mb-2">
                  <h3 className="text-sm font-medium text-gray-600">{stat.title}</h3>
                  <Icon className={`h-5 w-5 ${stat.color}`} />
                </div>
                <div className="space-y-1">
                  <div className="text-3xl font-bold text-gray-900">
                    {stat.value}
                  </div>
                  <p className="text-xs text-gray-500">{stat.description}</p>
                </div>
              </div>
            );
          })}
        </div>

        {/* Welcome Note */}
        <div className="mb-8 text-center text-gray-600">
          <p>Welcome to MindEase. Your personal dashboard will show insights from the Chrome extension once you install it. For now, explore the wellness tools and community features!</p>
        </div>

        {/* Chrome Extension Section */}
        <div className="screenshot-card rounded-2xl p-6 mb-8">
          <h3 className="text-lg font-semibold mb-2 text-gray-900">Chrome Extension (Coming Soon)</h3>
          <p className="text-sm text-gray-600 mb-4">
            Install extension to track screen time, detect toxic content, and get real-time interventions.
          </p>
          <button className="screenshot-btn rounded-lg px-6 py-3 text-sm font-medium">
            Install Extension
          </button>
        </div>

        {/* Get Started Section */}
        <div className="screenshot-card rounded-2xl p-6">
          <h3 className="text-lg font-semibold mb-2 text-gray-900">Get Started</h3>
          <p className="text-sm text-gray-600">
            Try the AI chatbot in Wellness, share a Hope Note in Community, or create flashcards in Learning!
          </p>
        </div>

        {/* Footer */}
        <footer className="py-8 text-center text-sm text-gray-500">
          <p>Made with Emergent</p>
        </footer>
      </div>
    </div>
  );
};

export default Dashboard;