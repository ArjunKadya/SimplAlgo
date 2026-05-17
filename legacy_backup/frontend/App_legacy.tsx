import React, { useState } from 'react';
import ProfessionalLayout from './components/layout/ProfessionalLayout';
import DashboardContainer from './components/layout/DashboardContainer';
import EnhancedTradingDashboard from './components/EnhancedTradingDashboard';
import QuantDashboard from './components/quant/QuantDashboard';
import EnhancedAPIFeatures from './components/api/EnhancedAPIFeatures';
import EnhancedAPITester from './components/api/EnhancedAPITester';
import HistoricalDataComponent from './components/api/HistoricalDataComponent';
import GTTOrdersComponent from './components/api/GTTOrdersComponent';
import PriceAlertsComponent from './components/api/PriceAlertsComponent';
import StreamingComponent from './components/api/StreamingComponent';
import SimplAlgoDashboard from './components/SimplAlgoDashboard';
import AIStrategyManager from './components/AIStrategyManager';
import AISignalAnalytics from './components/AISignalAnalytics';
import OptionChain from './components/OptionChain';
import MarketDepth from './components/MarketDepth';
import TechnicalAnalysis from './components/TechnicalAnalysis';
import StrategyBuilder from './components/StrategyBuilder';
import './App.css';

// Import future components (will be created)
// import TradingInterface from './components/trading/TradingInterface';
// import AnalyticsDashboard from './components/analytics/AnalyticsDashboard';

function App() {
  const [activeSection, setActiveSection] = useState('ai-dashboard');

  const renderContent = () => {
    switch (activeSection) {
      // AI-First Core Features (Primary)
      case 'ai-dashboard':
        return (
          <div className="p-6">
            <SimplAlgoDashboard />
          </div>
        );
      
      case 'ai-strategies':
        return (
          <div className="p-6">
            <AIStrategyManager />
          </div>
        );
      
      case 'ai-signals':
        return (
          <div className="p-6">
            <AISignalAnalytics />
          </div>
        );

      // Traditional Trading Features (Supporting)
      case 'dashboard':
        return <DashboardContainer />;
      
      case 'positions':
      case 'orders':
      case 'portfolio':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold text-white mb-4">
              {activeSection.charAt(0).toUpperCase() + activeSection.slice(1)}
            </h2>
            <EnhancedTradingDashboard />
          </div>
        );
      
      case 'option-chain':
        return <OptionChain />;
      
      case 'market-depth':
        return <MarketDepth />;
      
      case 'technical':
        return <TechnicalAnalysis />;
      
      case 'alpha158':
      case 'ml-signals':
      case 'volatility':
      case 'regime-detection':
        return <QuantDashboard symbol="NIFTY" />;
      
      case 'regime':
        return <QuantDashboard symbol="NIFTY" />;
      
      case 'api-features':
        return (
          <div className="p-6">
            <EnhancedAPIFeatures />
          </div>
        );
      
      case 'api-tester':
        return (
          <div className="p-6">
            <EnhancedAPITester />
          </div>
        );
      
      case 'historical-data':
        return (
          <div className="p-6">
            <HistoricalDataComponent />
          </div>
        );
      
      case 'gtt-orders':
        return (
          <div className="p-6">
            <GTTOrdersComponent />
          </div>
        );
      
      case 'price-alerts':
        return (
          <div className="p-6">
            <PriceAlertsComponent />
          </div>
        );
      
      case 'streaming':
        return (
          <div className="p-6">
            <StreamingComponent />
          </div>
        );
      
      case 'strategy-engine':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold text-white mb-4">Strategy Integration Engine</h2>
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="bg-gradient-to-r from-emerald-500 to-teal-500 p-6 rounded-lg">
                  <h3 className="text-white font-bold text-lg mb-2">Multi-Strategy Optimization</h3>
                  <p className="text-emerald-100">Portfolio-level strategy allocation and rebalancing</p>
                </div>
                <div className="bg-gradient-to-r from-blue-500 to-indigo-500 p-6 rounded-lg">
                  <h3 className="text-white font-bold text-lg mb-2">Performance Attribution</h3>
                  <p className="text-blue-100">Strategy-wise P&L analysis and contribution</p>
                </div>
              </div>
            </div>
          </div>
        );
      
      case 'builder':
        return (
          <div className="p-6">
            <StrategyBuilder strategies={[]} onStrategyChange={() => {}} />
          </div>
        );
      
      case 'backtest':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold text-white mb-4">Strategy Backtesting</h2>
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Backtest Configuration */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-white">Backtest Configuration</h3>
                  <div className="space-y-3">
                    <div>
                      <label className="block text-sm font-medium text-gray-300 mb-1">Strategy</label>
                      <select className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white">
                        <option>NIFTY Mean Reversion</option>
                        <option>Alpha158 ML Strategy</option>
                        <option>Options Momentum</option>
                      </select>
                    </div>
                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="block text-sm font-medium text-gray-300 mb-1">Start Date</label>
                        <input type="date" className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white" defaultValue="2023-01-01" />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-300 mb-1">End Date</label>
                        <input type="date" className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white" defaultValue="2024-12-31" />
                      </div>
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-300 mb-1">Initial Capital</label>
                      <input type="number" placeholder="1000000" className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white" />
                    </div>
                    <button className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition-colors">
                      Run Backtest
                    </button>
                  </div>
                </div>
                
                {/* Results Summary */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-white">Latest Results</h3>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="bg-gray-800 p-4 rounded-lg">
                      <div className="text-2xl font-bold text-green-500">+24.8%</div>
                      <div className="text-sm text-gray-400">Total Return</div>
                    </div>
                    <div className="bg-gray-800 p-4 rounded-lg">
                      <div className="text-2xl font-bold text-blue-400">1.8</div>
                      <div className="text-sm text-gray-400">Sharpe Ratio</div>
                    </div>
                    <div className="bg-gray-800 p-4 rounded-lg">
                      <div className="text-2xl font-bold text-yellow-400">-8.2%</div>
                      <div className="text-sm text-gray-400">Max Drawdown</div>
                    </div>
                    <div className="bg-gray-800 p-4 rounded-lg">
                      <div className="text-2xl font-bold text-purple-400">68%</div>
                      <div className="text-sm text-gray-400">Win Rate</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      
      case 'live-strategies':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold text-white mb-4">Live Trading Strategies</h2>
            <div className="space-y-4">
              {/* Active Strategies */}
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Active Strategies</h3>
                <div className="space-y-4">
                  {[
                    { name: 'NIFTY Mean Reversion', status: 'Running', pnl: '+₹12,450', trades: 8, winRate: '75%', color: 'green' },
                    { name: 'Options Momentum', status: 'Running', pnl: '+₹8,320', trades: 12, winRate: '67%', color: 'green' },
                    { name: 'Alpha158 ML', status: 'Paused', pnl: '-₹2,100', trades: 3, winRate: '33%', color: 'red' }
                  ].map((strategy, index) => (
                    <div key={index} className="flex items-center justify-between p-4 bg-gray-800 rounded-lg">
                      <div className="flex items-center space-x-4">
                        <div className={`w-3 h-3 rounded-full ${strategy.status === 'Running' ? 'bg-green-500' : 'bg-yellow-500'}`}></div>
                        <div>
                          <div className="font-medium text-white">{strategy.name}</div>
                          <div className="text-sm text-gray-400">{strategy.status}</div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-6 text-sm">
                        <div className="text-center">
                          <div className={`font-medium ${strategy.color === 'green' ? 'text-green-400' : 'text-red-400'}`}>{strategy.pnl}</div>
                          <div className="text-gray-400">P&L Today</div>
                        </div>
                        <div className="text-center">
                          <div className="font-medium text-white">{strategy.trades}</div>
                          <div className="text-gray-400">Trades</div>
                        </div>
                        <div className="text-center">
                          <div className="font-medium text-white">{strategy.winRate}</div>
                          <div className="text-gray-400">Win Rate</div>
                        </div>
                        <button className="bg-blue-600 text-white px-3 py-1 rounded text-sm hover:bg-blue-700">
                          Manage
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
              
              {/* Performance Overview */}
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Portfolio Performance</h3>
                <div className="grid grid-cols-4 gap-4">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-green-500">+₹18,670</div>
                    <div className="text-sm text-gray-400">Total P&L Today</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-400">23</div>
                    <div className="text-sm text-gray-400">Total Trades</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-purple-400">69.6%</div>
                    <div className="text-sm text-gray-400">Overall Win Rate</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-yellow-400">₹8,45,320</div>
                    <div className="text-sm text-gray-400">Portfolio Value</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      
      default:
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold text-white mb-4">
              {activeSection.split('-').map(word => 
                word.charAt(0).toUpperCase() + word.slice(1)
              ).join(' ')}
            </h2>
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
              <p className="text-gray-400">
                This section is under development. Coming soon with advanced features!
              </p>
            </div>
          </div>
        );
    }
  };

  return (
    <div className="App">
      <ProfessionalLayout
        activeSection={activeSection}
        onSectionChange={setActiveSection}
      >
        {renderContent()}
      </ProfessionalLayout>
    </div>
  );
}

export default App;
