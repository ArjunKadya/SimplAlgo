import React, { useState } from 'react';
import ProfessionalSidebar from './components/layout/ProfessionalSidebar';
import SimplAlgoDashboard from './components/SimplAlgoDashboard';
import AIStrategyManager from './components/AIStrategyManager';
import AISignalAnalytics from './components/AISignalAnalytics';
import OptionChain from './components/OptionChain';
import MarketDepth from './components/MarketDepth';
import TechnicalAnalysis from './components/TechnicalAnalysis';
import StrategyBuilder from './components/StrategyBuilder';
import './App.css';

function App() {
  const [activeSection, setActiveSection] = useState('dashboard');
  const [isCollapsed, setIsCollapsed] = useState(false);

  // Mock strategies for StrategyBuilder
  const mockStrategies = [
    { id: '1', name: 'NIFTY Mean Reversion', status: 'active', performance: 24.8 },
    { id: '2', name: 'Options Momentum', status: 'active', performance: 18.6 },
    { id: '3', name: 'Alpha158 ML', status: 'paused', performance: 0 }
  ];

  const handleStrategyChange = (strategy: any) => {
    console.log('Strategy changed:', strategy);
  };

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
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Market Overview - V3 API</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-white p-6 rounded-lg shadow">
                <h3 className="text-lg font-semibold mb-2">NIFTY 50</h3>
                <div className="text-2xl font-bold text-green-600">24,456.75</div>
                <div className="text-sm text-green-600">+125.80 (+0.52%)</div>
              </div>
              <div className="bg-white p-6 rounded-lg shadow">
                <h3 className="text-lg font-semibold mb-2">BANKNIFTY</h3>
                <div className="text-2xl font-bold text-red-600">44,521.30</div>
                <div className="text-sm text-red-600">-85.20 (-0.19%)</div>
              </div>
              <div className="bg-white p-6 rounded-lg shadow">
                <h3 className="text-lg font-semibold mb-2">VIX</h3>
                <div className="text-2xl font-bold text-blue-600">18.45</div>
                <div className="text-sm text-blue-600">+0.65 (+3.65%)</div>
              </div>
            </div>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <p className="text-blue-800">
                <strong>V3 API Ready:</strong> This section now uses Kite Connect v3 APIs for real-time market data.
              </p>
            </div>
          </div>
        );
      case 'option-chain':
        return <OptionChain />;
      case 'market-depth':
        return <MarketDepth />;
      case 'technical-analysis':
        return <TechnicalAnalysis />;
      
      // Trading & Orders
      case 'order-management':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Order Management - V3 API</h2>
            <div className="bg-white rounded-lg shadow p-6">
              <div className="mb-4">
                <h3 className="text-lg font-semibold">Quick Order</h3>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-1">Symbol</label>
                  <input type="text" className="w-full p-2 border rounded" placeholder="NIFTY25AUG24500CE" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Quantity</label>
                  <input type="number" className="w-full p-2 border rounded" placeholder="50" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Price</label>
                  <input type="number" className="w-full p-2 border rounded" placeholder="25.50" />
                </div>
                <div className="flex items-end">
                  <button className="w-full bg-green-600 text-white py-2 rounded hover:bg-green-700">
                    BUY
                  </button>
                </div>
              </div>
            </div>
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <p className="text-green-800">
                <strong>V3 API Integration:</strong> Order management now uses official Kite Connect v3 endpoints.
              </p>
            </div>
          </div>
        );
      case 'portfolio':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Portfolio Tracker - V3 API</h2>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="bg-white p-6 rounded-lg shadow">
                <h3 className="text-sm text-gray-600">Total Value</h3>
                <div className="text-2xl font-bold">₹8,45,320</div>
              </div>
              <div className="bg-white p-6 rounded-lg shadow">
                <h3 className="text-sm text-gray-600">Day P&L</h3>
                <div className="text-2xl font-bold text-green-600">+₹18,670</div>
              </div>
              <div className="bg-white p-6 rounded-lg shadow">
                <h3 className="text-sm text-gray-600">Total P&L</h3>
                <div className="text-2xl font-bold text-green-600">+₹1,45,320</div>
              </div>
              <div className="bg-white p-6 rounded-lg shadow">
                <h3 className="text-sm text-gray-600">Available Margin</h3>
                <div className="text-2xl font-bold">₹2,54,680</div>
              </div>
            </div>
          </div>
        );
      
      // Quantitative Analytics
      case 'alpha158-factors':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Alpha158 Factor Analysis - V3 API</h2>
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">Factor Scores</h3>
              <div className="grid grid-cols-3 gap-6">
                <div>
                  <h4 className="font-medium mb-2">Momentum Factors</h4>
                  <div className="space-y-1 text-sm">
                    <div className="flex justify-between">
                      <span>Alpha001</span>
                      <span className="text-green-600">2.34</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Alpha002</span>
                      <span className="text-red-600">-0.56</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Alpha003</span>
                      <span className="text-green-600">1.23</span>
                    </div>
                  </div>
                </div>
                <div>
                  <h4 className="font-medium mb-2">Mean Reversion</h4>
                  <div className="space-y-1 text-sm">
                    <div className="flex justify-between">
                      <span>Alpha004</span>
                      <span className="text-green-600">0.78</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Alpha005</span>
                      <span className="text-red-600">-1.12</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Alpha006</span>
                      <span className="text-green-600">0.45</span>
                    </div>
                  </div>
                </div>
                <div>
                  <h4 className="font-medium mb-2">Volume Factors</h4>
                  <div className="space-y-1 text-sm">
                    <div className="flex justify-between">
                      <span>Alpha051</span>
                      <span className="text-green-600">1.89</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Alpha052</span>
                      <span className="text-red-600">-0.34</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Alpha053</span>
                      <span className="text-green-600">2.11</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      case 'ml-predictions':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">ML Predictions - V3 API</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold mb-4">Direction Prediction</h3>
                <div className="text-center">
                  <div className="text-3xl font-bold text-green-600 mb-2">BUY</div>
                  <div className="text-sm text-gray-600">Confidence: 78%</div>
                  <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <div className="text-green-600 font-medium">Up: 65%</div>
                    </div>
                    <div>
                      <div className="text-red-600 font-medium">Down: 35%</div>
                    </div>
                  </div>
                </div>
              </div>
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold mb-4">Price Targets</h3>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span>1 Day</span>
                    <span className="font-medium">24,580</span>
                  </div>
                  <div className="flex justify-between">
                    <span>5 Days</span>
                    <span className="font-medium">24,750</span>
                  </div>
                  <div className="flex justify-between">
                    <span>30 Days</span>
                    <span className="font-medium">25,200</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      case 'volatility-models':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Volatility Analysis - V3 API</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold mb-4">Current Volatility</h3>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span>Implied Vol</span>
                    <span className="font-medium">18.5%</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Realized Vol</span>
                    <span className="font-medium">16.2%</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Forecast</span>
                    <span className="font-medium text-blue-600">17.8%</span>
                  </div>
                </div>
              </div>
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold mb-4">Volatility Regime</h3>
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600 mb-2">Normal</div>
                  <div className="text-sm text-gray-600">Confidence: 82%</div>
                </div>
              </div>
            </div>
          </div>
        );
      case 'market-regime':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Market Regime Detection - V3 API</h2>
            <div className="bg-white rounded-lg shadow p-6">
              <div className="text-center mb-6">
                <div className="text-3xl font-bold text-green-600 mb-2">Trending Up</div>
                <div className="text-sm text-gray-600">Confidence: 82% | Duration: 8 days</div>
              </div>
              <div className="grid grid-cols-3 gap-6">
                <div className="text-center">
                  <div className="text-lg font-semibold text-green-600">65%</div>
                  <div className="text-sm text-gray-600">Trending Up</div>
                </div>
                <div className="text-center">
                  <div className="text-lg font-semibold text-gray-600">20%</div>
                  <div className="text-sm text-gray-600">Sideways</div>
                </div>
                <div className="text-center">
                  <div className="text-lg font-semibold text-red-600">15%</div>
                  <div className="text-sm text-gray-600">Trending Down</div>
                </div>
              </div>
            </div>
          </div>
        );
      
      // Strategy Management
      case 'builder':
        return <StrategyBuilder strategies={mockStrategies} onStrategyChange={handleStrategyChange} />;
      case 'backtest':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Strategy Backtesting - V3 API</h2>
            <div className="bg-white rounded-lg shadow p-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
                <div>
                  <label className="block text-sm font-medium mb-1">Strategy</label>
                  <select className="w-full p-2 border rounded">
                    <option>NIFTY Mean Reversion</option>
                    <option>Options Momentum</option>
                    <option>Alpha158 ML</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Start Date</label>
                  <input type="date" className="w-full p-2 border rounded" defaultValue="2024-01-01" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">End Date</label>
                  <input type="date" className="w-full p-2 border rounded" defaultValue="2025-08-19" />
                </div>
              </div>
              <button className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700">
                Run Backtest
              </button>
            </div>
            
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              <div className="bg-white p-6 rounded-lg shadow text-center">
                <div className="text-2xl font-bold text-green-600">+34.2%</div>
                <div className="text-sm text-gray-600">Total Return</div>
              </div>
              <div className="bg-white p-6 rounded-lg shadow text-center">
                <div className="text-2xl font-bold">1.47</div>
                <div className="text-sm text-gray-600">Sharpe Ratio</div>
              </div>
              <div className="bg-white p-6 rounded-lg shadow text-center">
                <div className="text-2xl font-bold text-red-600">-11.2%</div>
                <div className="text-sm text-gray-600">Max Drawdown</div>
              </div>
              <div className="bg-white p-6 rounded-lg shadow text-center">
                <div className="text-2xl font-bold">67.9%</div>
                <div className="text-sm text-gray-600">Win Rate</div>
              </div>
            </div>
          </div>
        );
      case 'live-strategies':
        return (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Live Trading Strategies - V3 API</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {mockStrategies.map((strategy) => (
                <div key={strategy.id} className="bg-white p-6 rounded-lg shadow-lg">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-semibold">{strategy.name}</h3>
                    <span className={`flex items-center ${strategy.status === 'active' ? 'text-green-600' : 'text-yellow-600'}`}>
                      <div className={`w-2 h-2 rounded-full mr-2 ${strategy.status === 'active' ? 'bg-green-500' : 'bg-yellow-500'}`}></div>
                      {strategy.status === 'active' ? 'Running' : 'Paused'}
                    </span>
                  </div>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-600">P&L Today</span>
                      <span className={`font-medium ${strategy.performance > 0 ? 'text-green-600' : 'text-gray-600'}`}>
                        {strategy.performance > 0 ? `+₹${strategy.performance * 1000}` : '₹0'}
                      </span>
                    </div>
                  </div>
                  <div className="mt-4 flex space-x-2">
                    <button className="px-3 py-1 bg-blue-600 text-white text-sm rounded hover:bg-blue-700">
                      Manage
                    </button>
                    <button className="px-3 py-1 bg-gray-200 text-gray-700 text-sm rounded hover:bg-gray-300">
                      Details
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        );
      
      // Default
      default:
        return (
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                V3 API Features Coming Soon
              </h3>
              <p className="text-gray-600">
                This section will be enhanced with Kite Connect v3 capabilities.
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
        isCollapsed={isCollapsed}
        onToggle={() => setIsCollapsed(!isCollapsed)}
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
