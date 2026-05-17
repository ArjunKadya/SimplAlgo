import React, { useState } from 'react';
import { Settings, Play, Pause, BarChart3, TrendingUp } from 'lucide-react';

interface Strategy {
  id: string;
  name: string;
  status: 'active' | 'inactive';
  signals: any[];
}

interface StrategyBuilderProps {
  strategies: Strategy[];
  onStrategyChange: (strategies: Strategy[]) => void;
}

const StrategyBuilder: React.FC<StrategyBuilderProps> = ({ strategies, onStrategyChange }) => {
  const [showConfig, setShowConfig] = useState(false);

  // Mock strategy templates
  const strategyTemplates = [
    {
      id: 'nifty-banknifty-pairs',
      name: 'NIFTY-BANKNIFTY Pairs',
      description: 'Statistical arbitrage between indices',
      expectedWinRate: '68%',
      expectedSharpe: '1.8',
      status: 'active' as const
    },
    {
      id: 'alpha158-ml',
      name: 'Alpha158 ML Ensemble',
      description: 'Machine learning with 158 alpha factors',
      expectedWinRate: '62%',
      expectedSharpe: '1.4',
      status: 'inactive' as const
    },
    {
      id: 'volatility-surface',
      name: 'Volatility Surface Arbitrage',
      description: 'Options volatility mispricing detection',
      expectedWinRate: '74%',
      expectedSharpe: '2.1',
      status: 'inactive' as const
    },
    {
      id: 'gamma-scalping',
      name: 'Gamma Scalping',
      description: 'Delta-neutral gamma extraction',
      expectedWinRate: '71%',
      expectedSharpe: '1.9',
      status: 'inactive' as const
    }
  ];

  const toggleStrategy = (strategyId: string) => {
    const strategy = strategyTemplates.find(s => s.id === strategyId);
    if (!strategy) return;

    const existingIndex = strategies.findIndex(s => s.id === strategyId);
    const newStrategies = [...strategies];

    if (existingIndex >= 0) {
      // Toggle existing strategy
      newStrategies[existingIndex] = {
        ...newStrategies[existingIndex],
        status: newStrategies[existingIndex].status === 'active' ? 'inactive' : 'active'
      };
    } else {
      // Add new strategy
      newStrategies.push({
        id: strategyId,
        name: strategy.name,
        status: 'active',
        signals: []
      });
    }

    onStrategyChange(newStrategies);
  };

  const getStrategyStatus = (strategyId: string) => {
    const strategy = strategies.find(s => s.id === strategyId);
    return strategy?.status || 'inactive';
  };

  return (
    <div className="bg-gray-800 rounded-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <BarChart3 className="w-5 h-5 text-blue-400" />
          <h2 className="text-xl font-semibold text-white">Strategy Builder</h2>
        </div>
        <button
          onClick={() => setShowConfig(!showConfig)}
          className="p-2 bg-gray-700 hover:bg-gray-600 rounded"
        >
          <Settings className="w-4 h-4 text-gray-300" />
        </button>
      </div>

      {/* Active Strategies Summary */}
      <div className="mb-6">
        <h3 className="text-sm font-semibold text-gray-300 mb-2">Active Strategies</h3>
        <div className="grid grid-cols-2 gap-3">
          <div className="bg-gray-700 rounded p-3">
            <div className="text-sm text-gray-400">Running</div>
            <div className="text-lg font-semibold text-green-400">
              {strategies.filter(s => s.status === 'active').length}
            </div>
          </div>
          <div className="bg-gray-700 rounded p-3">
            <div className="text-sm text-gray-400">Expected Sharpe</div>
            <div className="text-lg font-semibold text-white">1.6</div>
          </div>
        </div>
      </div>

      {/* Strategy Templates */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-gray-300">Strategy Templates</h3>
        
        {strategyTemplates.map((template) => {
          const isActive = getStrategyStatus(template.id) === 'active';
          
          return (
            <div key={template.id} className="bg-gray-700 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <div>
                  <h4 className="text-white font-semibold">{template.name}</h4>
                  <p className="text-sm text-gray-400">{template.description}</p>
                </div>
                <button
                  onClick={() => toggleStrategy(template.id)}
                  className={`p-2 rounded ${
                    isActive 
                      ? 'bg-green-600 hover:bg-green-700 text-white' 
                      : 'bg-gray-600 hover:bg-gray-500 text-gray-300'
                  }`}
                >
                  {isActive ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                </button>
              </div>

              <div className="grid grid-cols-3 gap-3 text-xs">
                <div className="bg-gray-600 rounded p-2">
                  <div className="text-gray-400">Win Rate</div>
                  <div className="text-green-400 font-semibold">{template.expectedWinRate}</div>
                </div>
                <div className="bg-gray-600 rounded p-2">
                  <div className="text-gray-400">Sharpe</div>
                  <div className="text-blue-400 font-semibold">{template.expectedSharpe}</div>
                </div>
                <div className="bg-gray-600 rounded p-2">
                  <div className="text-gray-400">Status</div>
                  <div className={`font-semibold ${isActive ? 'text-green-400' : 'text-gray-400'}`}>
                    {isActive ? 'Active' : 'Inactive'}
                  </div>
                </div>
              </div>

              {isActive && (
                <div className="mt-3 pt-3 border-t border-gray-600">
                  <div className="flex items-center space-x-2 text-xs text-green-400">
                    <TrendingUp className="w-3 h-3" />
                    <span>Strategy is generating signals</span>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Configuration Panel */}
      {showConfig && (
        <div className="mt-6 bg-gray-700 rounded-lg p-4">
          <h3 className="text-sm font-semibold text-white mb-3">Strategy Configuration</h3>
          
          <div className="space-y-3">
            <div>
              <label className="text-xs text-gray-400">Risk Per Trade (%)</label>
              <input 
                type="number" 
                defaultValue="2"
                className="w-full mt-1 px-2 py-1 bg-gray-600 text-white rounded text-sm"
              />
            </div>
            
            <div>
              <label className="text-xs text-gray-400">Max Positions</label>
              <input 
                type="number" 
                defaultValue="5"
                className="w-full mt-1 px-2 py-1 bg-gray-600 text-white rounded text-sm"
              />
            </div>
            
            <div>
              <label className="text-xs text-gray-400">Kelly Fraction</label>
              <input 
                type="number" 
                step="0.1"
                defaultValue="0.25"
                className="w-full mt-1 px-2 py-1 bg-gray-600 text-white rounded text-sm"
              />
            </div>
            
            <button className="w-full mt-3 bg-blue-600 hover:bg-blue-700 text-white py-2 rounded text-sm">
              Update Configuration
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default StrategyBuilder;
