import React, { useState } from 'react';
import { 
  Activity, 
  BarChart3, 
  Target, 
  Gauge,
  ArrowUpDown,
  DollarSign
} from 'lucide-react';

const MarketMicrostructureSimple: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'overview' | 'orderflow' | 'obi' | 'vwap' | 'trade-flow' | 'impact'>('overview');

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-white flex items-center space-x-2">
            <Activity className="h-6 w-6 text-blue-400" />
            <span>Market Microstructure Analysis (Debug Version)</span>
          </h2>
        </div>

        {/* Tab Navigation */}
        <div className="flex space-x-1 bg-gray-700 rounded-lg p-1">
          {[
            { id: 'overview', label: 'Overview', icon: <Gauge className="h-4 w-4" /> },
            { id: 'orderflow', label: 'Order Flow', icon: <Activity className="h-4 w-4" /> },
            { id: 'obi', label: 'Order Book', icon: <BarChart3 className="h-4 w-4" /> },
            { id: 'vwap', label: 'VWAP', icon: <Target className="h-4 w-4" /> },
            { id: 'trade-flow', label: 'Trade Flow', icon: <ArrowUpDown className="h-4 w-4" /> },
            { id: 'impact', label: 'Market Impact', icon: <DollarSign className="h-4 w-4" /> },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-300 hover:bg-gray-600'
              }`}
            >
              {tab.icon}
              <span>{tab.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        {activeTab === 'overview' && (
          <div>
            <h3 className="text-lg font-semibold text-white mb-4">Overview Tab</h3>
            <p className="text-gray-300">This is the overview content.</p>
          </div>
        )}
        
        {activeTab === 'orderflow' && (
          <div>
            <h3 className="text-lg font-semibold text-white mb-4">Order Flow Tab</h3>
            <p className="text-gray-300">Advanced Order Flow visualization would go here.</p>
            <div className="mt-4 p-4 bg-gray-700 rounded">
              <p className="text-yellow-300">🔧 Debug: Order Flow tab is working!</p>
            </div>
          </div>
        )}
        
        {activeTab === 'obi' && (
          <div>
            <h3 className="text-lg font-semibold text-white mb-4">Order Book Imbalance</h3>
            <p className="text-gray-300">OBI analysis would go here.</p>
          </div>
        )}
        
        {activeTab === 'vwap' && (
          <div>
            <h3 className="text-lg font-semibold text-white mb-4">VWAP Analysis</h3>
            <p className="text-gray-300">VWAP analysis would go here.</p>
          </div>
        )}
        
        {activeTab === 'trade-flow' && (
          <div>
            <h3 className="text-lg font-semibold text-white mb-4">Trade Flow</h3>
            <p className="text-gray-300">Trade flow analysis would go here.</p>
          </div>
        )}
        
        {activeTab === 'impact' && (
          <div>
            <h3 className="text-lg font-semibold text-white mb-4">Market Impact</h3>
            <p className="text-gray-300">Market impact analysis would go here.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default MarketMicrostructureSimple;
