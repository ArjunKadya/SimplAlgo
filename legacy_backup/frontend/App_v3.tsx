import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import ProfessionalSidebar from './components/layout/ProfessionalSidebar';
import SimplAlgoDashboard from './components/SimplAlgoDashboard';
import AIStrategyManager from './components/AIStrategyManager';
import AISignalAnalytics from './components/AISignalAnalytics';
import OptionChain from './components/OptionChain';
import MarketDepth from './components/MarketDepth';
import TechnicalAnalysis from './components/TechnicalAnalysis';
import StrategyBuilder from './components/StrategyBuilder';

// V3 API Components
import KiteV3Dashboard from './components/v3/KiteV3Dashboard';
import V3OrderManager from './components/v3/V3OrderManager';
import V3PortfolioTracker from './components/v3/V3PortfolioTracker';
import V3QuantAnalytics from './components/v3/V3QuantAnalytics';
import V3BacktestResults from './components/v3/V3BacktestResults';

import './App.css';

function App() {
  const [activeSection, setActiveSection] = useState('dashboard');

  const renderMainContent = () => {
    switch (activeSection) {
      // AI-First Dashboard
      case 'dashboard':
        return <SimplAlgoDashboard />;
      
      // AI Trading Engine
      case 'ai-strategy':
        return <AIStrategyManager />;
      case 'signal-analytics':
        return <AISignalAnalytics />;
      
      // Market Data & Analysis
      case 'market-overview':
        return <KiteV3Dashboard />;
      case 'option-chain':
        return <OptionChain />;
      case 'market-depth':
        return <MarketDepth />;
      case 'technical-analysis':
        return <TechnicalAnalysis />;
      
      // Trading & Orders (V3)
      case 'order-management':
        return <V3OrderManager />;
      case 'portfolio':
        return <V3PortfolioTracker />;
      
      // Quantitative Analytics (V3)
      case 'alpha158-factors':
        return <V3QuantAnalytics section="alpha158" />;
      case 'ml-predictions':
        return <V3QuantAnalytics section="ml-predictions" />;
      case 'volatility-models':
        return <V3QuantAnalytics section="volatility" />;
      case 'market-regime':
        return <V3QuantAnalytics section="regime" />;
      
      // Strategy Management
      case 'builder':
        return <StrategyBuilder />;
      case 'backtest':
        return <V3BacktestResults />;
      case 'live-strategies':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Live Trading Strategies</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {/* Strategy Cards */}
              <div className="bg-white p-6 rounded-lg shadow-lg">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold">NIFTY Mean Reversion</h3>
                  <span className="flex items-center text-green-600">
                    <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                    Running
                  </span>
                </div>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">P&L Today</span>
                    <span className="text-green-600 font-medium">+₹15,450</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Trades</span>
                    <span className="font-medium">8</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Win Rate</span>
                    <span className="font-medium">75%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Max Drawdown</span>
                    <span className="text-red-600 font-medium">-8.2%</span>
                  </div>
                </div>
                <div className="mt-4 flex space-x-2">
                  <button className="px-3 py-1 bg-blue-600 text-white text-sm rounded hover:bg-blue-700">
                    Manage
                  </button>
                  <button className="px-3 py-1 bg-gray-200 text-gray-700 text-sm rounded hover:bg-gray-300">
                    View Details
                  </button>
                </div>
              </div>

              <div className="bg-white p-6 rounded-lg shadow-lg">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold">Options Momentum</h3>
                  <span className="flex items-center text-green-600">
                    <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                    Running
                  </span>
                </div>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">P&L Today</span>
                    <span className="text-green-600 font-medium">+₹8,320</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Trades</span>
                    <span className="font-medium">12</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Win Rate</span>
                    <span className="font-medium">67%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Max Drawdown</span>
                    <span className="text-red-600 font-medium">-11.5%</span>
                  </div>
                </div>
                <div className="mt-4 flex space-x-2">
                  <button className="px-3 py-1 bg-blue-600 text-white text-sm rounded hover:bg-blue-700">
                    Manage
                  </button>
                  <button className="px-3 py-1 bg-gray-200 text-gray-700 text-sm rounded hover:bg-gray-300">
                    View Details
                  </button>
                </div>
              </div>

              <div className="bg-white p-6 rounded-lg shadow-lg">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold">Alpha158 ML</h3>
                  <span className="flex items-center text-yellow-600">
                    <div className="w-2 h-2 bg-yellow-500 rounded-full mr-2"></div>
                    Paused
                  </span>
                </div>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">P&L Today</span>
                    <span className="text-gray-600 font-medium">₹0</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Trades</span>
                    <span className="font-medium">0</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Win Rate</span>
                    <span className="font-medium">72%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Max Drawdown</span>
                    <span className="text-red-600 font-medium">-6.8%</span>
                  </div>
                </div>
                <div className="mt-4 flex space-x-2">
                  <button className="px-3 py-1 bg-green-600 text-white text-sm rounded hover:bg-green-700">
                    Start
                  </button>
                  <button className="px-3 py-1 bg-gray-200 text-gray-700 text-sm rounded hover:bg-gray-300">
                    View Details
                  </button>
                </div>
              </div>
            </div>

            {/* Portfolio Performance */}
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <h3 className="text-lg font-semibold mb-4">Portfolio Performance</h3>
              <div className="grid grid-cols-4 gap-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600">+₹18,670</div>
                  <div className="text-sm text-gray-600">Total P&L Today</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold">23</div>
                  <div className="text-sm text-gray-600">Total Trades</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold">69.6%</div>
                  <div className="text-sm text-gray-600">Overall Win Rate</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-yellow-600">₹8,45,320</div>
                  <div className="text-sm text-gray-600">Portfolio Value</div>
                </div>
              </div>
            </div>
          </div>
        );
      
      // Default
      default:
        return (
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Advanced Features Coming Soon
              </h3>
              <p className="text-gray-600">
                This section will be enhanced with v3 API capabilities.
              </p>
            </div>
          </div>
        );
    }
  };

  return (
    <div className="flex h-screen bg-gray-100">
      <ProfessionalSidebar 
        activeSection={activeSection} 
        onSectionChange={setActiveSection} 
      />
      <main className="flex-1 overflow-auto">
        <div className="p-6">
          {renderMainContent()}
        </div>
      </main>
    </div>
  );
}

export default App;
