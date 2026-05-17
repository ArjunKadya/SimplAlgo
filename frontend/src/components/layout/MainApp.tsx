import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { TrendingUp } from 'lucide-react';
import ProfessionalLayout from './ProfessionalLayout';
import TradingDashboard from '../TradingDashboard';
import QuantDashboard from '../quant/QuantDashboard';
import SimplAlgoDashboard from '../SimplAlgoDashboard';
import PriceAlertsComponentV3 from '../api/PriceAlertsComponent_v3';
import AIStrategyManager from '../AIStrategyManager';
import AISignalAnalytics from '../AISignalAnalytics';
import MasterSignalGenerator from '../signals/MasterSignalGenerator';
import OptionChain from '../OptionChain';
import MarketDepth from '../MarketDepth';
import TechnicalAnalysis from '../TechnicalAnalysis';
import StrategyBuilder from '../StrategyBuilder';
import { TokenManagementPage } from '../token/TokenManagementPage';

interface MainAppProps {
  defaultSection?: string;
}

const MainApp: React.FC<MainAppProps> = ({ defaultSection }) => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  
  // Get section from URL params, props, or default to dashboard
  const [activeSection, setActiveSection] = useState(
    searchParams.get('section') || defaultSection || 'dashboard'
  );

  // Handle legacy URL redirects for token management
  useEffect(() => {
    const section = searchParams.get('section');
    if (section === 'token-management') {
      // Redirect to the new token management route
      navigate('/token-management', { replace: true });
      return;
    }
  }, [searchParams, navigate]);

  // Update URL when section changes
  const handleSectionChange = (section: string) => {
    setActiveSection(section);
    navigate(`/dashboard?section=${section}`, { replace: true });
  };

  const renderContent = () => {
    switch (activeSection) {
      // 📊 MAIN DASHBOARD (Primary Landing Page)
      case 'dashboard':
        return (
          <div className="p-6">
            <TradingDashboard />
          </div>
        );

      // 🧠 QUANT & AI SECTION
      case 'quant':
      case 'quant-analytics':
        return (
          <div className="p-6">
            <QuantDashboard symbol="NIFTY" />
          </div>
        );

      // 🎯 SIMPLALGO DASHBOARD
      case 'simplalgo':
        return (
          <div className="p-6">
            <SimplAlgoDashboard />
          </div>
        );

      // 🚨 PRICE ALERTS
      case 'alerts':
      case 'price-alerts':
        return (
          <div className="p-6">
            <PriceAlertsComponentV3 />
          </div>
        );

      // 🤖 AI STRATEGY MANAGER
      case 'ai-strategy':
      case 'ai-strategies':
        return (
          <div className="p-6">
            <AIStrategyManager />
          </div>
        );

      // 📈 AI SIGNAL ANALYTICS
      case 'ai-analytics':
        return (
          <div className="p-6">
            <AISignalAnalytics />
          </div>
        );

      // 🎯 MASTER SIGNAL GENERATOR
      case 'master-signals':
        return (
          <div className="p-6">
            <MasterSignalGenerator />
          </div>
        );

      // 📊 OPTION CHAIN
      case 'option-chain':
        return (
          <div className="p-6">
            <OptionChain />
          </div>
        );

      // 📈 MARKET DEPTH
      case 'market-depth':
        return (
          <div className="p-6">
            <MarketDepth />
          </div>
        );

      // 📊 TECHNICAL ANALYSIS
      case 'technical':
        return (
          <div className="p-6">
            <TechnicalAnalysis />
          </div>
        );

      // 🏗️ STRATEGY BUILDER
      case 'strategy-builder':
        return (
          <div className="p-6">
            <StrategyBuilder 
              strategies={[]} 
              onStrategyChange={() => {}} 
            />
          </div>
        );

      // 🔑 TOKEN MANAGEMENT
      case 'token':
      case 'token-management':
        return (
          <div className="p-6">
            <TokenManagementPage />
          </div>
        );

      default:
        return (
          <div className="p-6 text-center">
            <div className="text-gray-400 mb-4">
              <TrendingUp className="w-16 h-16 mx-auto mb-4" />
              <h2 className="text-2xl font-bold mb-2">Section Not Found</h2>
              <p>The requested section could not be found.</p>
            </div>
            <div className="flex justify-center gap-4">
              <button
                onClick={() => handleSectionChange('dashboard')}
                className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-md"
              >
                Go to Dashboard
              </button>
            </div>
          </div>
        );
    }
  };

  return (
    <ProfessionalLayout activeSection={activeSection} onSectionChange={handleSectionChange}>
      {renderContent()}
    </ProfessionalLayout>
  );
};

export default MainApp;
