/**
 * Master Signal Generator Component
 * Reduces cognitive load with clear, actionable signals using traffic light system
 */

import React, { useState, useEffect, useCallback } from 'react';
import { 
  Target, 
  TrendingUp, 
  TrendingDown, 
  Eye, 
  Brain,
  DollarSign,
  Clock,
  Activity,
  CheckCircle,
  XCircle,
  RefreshCw
} from 'lucide-react';

interface MasterSignal {
  action: 'BUY' | 'SELL' | 'WAIT';
  symbol: string;
  confidence: number; // 0.0 to 1.0
  strength: 'WEAK' | 'MODERATE' | 'STRONG';
  position_size: number;
  target_price: number;
  stop_loss: number;
  reasoning: string;
  timeframe: string;
  strategies_agreed: number;
  total_strategies: number;
  last_updated: string;
  kelly_fraction: number;
  expected_return: number;
  risk_reward_ratio: number;
}

interface StrategyContribution {
  name: string;
  signal: 'BUY' | 'SELL' | 'NEUTRAL';
  confidence: number;
  weight: number;
}

interface MasterSignalResponse {
  master_signal: MasterSignal;
  strategy_breakdown: StrategyContribution[];
  market_context: {
    volatility_regime: string;
    trend_strength: number;
    market_hours: string;
  };
}

interface MasterSignalGeneratorProps {
  symbol?: string;
  accountBalance?: number;
  refreshInterval?: number;
  showDetails?: boolean;
}

const MasterSignalGenerator: React.FC<MasterSignalGeneratorProps> = ({
  symbol = 'NIFTY',
  accountBalance = 1000000,
  refreshInterval = 30000, // 30 seconds
  showDetails = true
}) => {
  const [masterSignal, setMasterSignal] = useState<MasterSignal | null>(null);
  const [strategyBreakdown, setStrategyBreakdown] = useState<StrategyContribution[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastRefresh, setLastRefresh] = useState<Date>(new Date());

  const fetchMasterSignal = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/v3/master-signal/generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          symbols: [symbol],
          account_balance: accountBalance
        })
      });

      if (!response.ok) {
        throw new Error('Failed to fetch master signal');
      }

      const data: MasterSignalResponse = await response.json();
      
      if (data.master_signal) {
        setMasterSignal(data.master_signal);
        setStrategyBreakdown(data.strategy_breakdown || []);
        setLastRefresh(new Date());
      }
    } catch (err) {
      console.error('Error fetching master signal:', err);
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }, [symbol, accountBalance]);

  // Initial fetch and periodic refresh
  useEffect(() => {
    fetchMasterSignal();
    
    const interval = setInterval(fetchMasterSignal, refreshInterval);
    return () => clearInterval(interval);
  }, [fetchMasterSignal, refreshInterval]);

  const getActionIcon = (action: string) => {
    switch (action) {
      case 'BUY':
        return <TrendingUp className="w-6 h-6 text-green-400" />;
      case 'SELL':
        return <TrendingDown className="w-6 h-6 text-red-400" />;
      default:
        return <Eye className="w-6 h-6 text-yellow-400" />;
    }
  };

  const getConfidenceText = (confidence: number) => {
    if (confidence >= 0.85) return 'HIGH CONFIDENCE';
    if (confidence >= 0.60) return 'MEDIUM CONFIDENCE';
    return 'LOW CONFIDENCE';
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0
    }).format(amount);
  };

  const formatPercentage = (value: number) => {
    return `${(value * 100).toFixed(1)}%`;
  };

  if (loading && !masterSignal) {
    return (
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <div className="flex items-center justify-center space-x-3">
          <RefreshCw className="w-6 h-6 text-blue-400 animate-spin" />
          <span className="text-white text-lg">Analyzing market signals...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-gray-900 border border-red-800 rounded-xl p-6">
        <div className="flex items-center space-x-3 text-red-400">
          <XCircle className="w-6 h-6" />
          <div>
            <h3 className="font-semibold">Signal Generation Error</h3>
            <p className="text-sm text-gray-400">{error}</p>
            <button 
              onClick={fetchMasterSignal}
              className="mt-2 text-blue-400 hover:text-blue-300 text-sm underline"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (!masterSignal) {
    return (
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <div className="text-center text-gray-400">
          <Target className="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p>No signals available</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Traffic Light Signal Display */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <Brain className="w-6 h-6 text-blue-400" />
            <h2 className="text-xl font-bold text-white">Master Signal</h2>
            {loading && <RefreshCw className="w-4 h-4 text-blue-400 animate-spin" />}
          </div>
          
          <div className="flex items-center space-x-2 text-sm text-gray-400">
            <Clock className="w-4 h-4" />
            <span>Updated {lastRefresh.toLocaleTimeString()}</span>
          </div>
        </div>

        {/* Main Signal Display */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Traffic Light */}
          <div className="text-center">
            <div className="relative mx-auto w-20 h-32 bg-black rounded-xl border-2 border-gray-700 mb-4">
              {/* Traffic Light Bulbs */}
              <div className="absolute top-2 left-1/2 transform -translate-x-1/2 space-y-2">
                <div 
                  className={`w-6 h-6 rounded-full ${
                    masterSignal.action !== 'WAIT' && masterSignal.confidence >= 0.85 
                      ? 'bg-green-500 shadow-green-500/50 shadow-lg' 
                      : 'bg-gray-700'
                  }`}
                />
                <div 
                  className={`w-6 h-6 rounded-full ${
                    masterSignal.action !== 'WAIT' && masterSignal.confidence >= 0.60 && masterSignal.confidence < 0.85
                      ? 'bg-yellow-500 shadow-yellow-500/50 shadow-lg' 
                      : 'bg-gray-700'
                  }`}
                />
                <div 
                  className={`w-6 h-6 rounded-full ${
                    masterSignal.action === 'WAIT' || masterSignal.confidence < 0.60
                      ? 'bg-red-500 shadow-red-500/50 shadow-lg' 
                      : 'bg-gray-700'
                  }`}
                />
              </div>
            </div>
            
            <div className="text-center">
              <div className="text-3xl font-bold text-white mb-1">{masterSignal.action}</div>
              <div className="text-sm text-gray-400">{getConfidenceText(masterSignal.confidence)}</div>
            </div>
          </div>

          {/* Signal Details */}
          <div className="lg:col-span-2 space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center space-x-2 mb-2">
                  {getActionIcon(masterSignal.action)}
                  <span className="text-white font-semibold">{masterSignal.symbol}</span>
                </div>
                <div className="text-2xl font-bold text-white">{formatPercentage(masterSignal.confidence)}</div>
                <div className="text-sm text-gray-400">Confidence</div>
              </div>

              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center space-x-2 mb-2">
                  <DollarSign className="w-5 h-5 text-green-400" />
                  <span className="text-white font-semibold">Position Size</span>
                </div>
                <div className="text-2xl font-bold text-white">{formatCurrency(masterSignal.position_size)}</div>
                <div className="text-sm text-gray-400">Kelly: {formatPercentage(masterSignal.kelly_fraction)}</div>
              </div>
            </div>

            {/* Agreement Indicator */}
            <div className="bg-gray-800 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-white font-semibold">Strategy Agreement</span>
                <span className="text-blue-400">{masterSignal.strategies_agreed}/{masterSignal.total_strategies}</span>
              </div>
              <div className="w-full bg-gray-700 rounded-full h-2">
                <div 
                  className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${(masterSignal.strategies_agreed / masterSignal.total_strategies) * 100}%` }}
                />
              </div>
              <div className="text-sm text-gray-400 mt-1">
                {formatPercentage(masterSignal.strategies_agreed / masterSignal.total_strategies)} agreement
              </div>
            </div>
          </div>
        </div>

        {/* Reasoning */}
        <div className="mt-6 bg-gray-800 rounded-lg p-4">
          <h4 className="text-white font-semibold mb-2">Signal Reasoning</h4>
          <p className="text-gray-300">{masterSignal.reasoning}</p>
        </div>

        {/* Price Targets */}
        {masterSignal.action !== 'WAIT' && (
          <div className="mt-4 grid grid-cols-3 gap-4">
            <div className="bg-gray-800 rounded-lg p-3 text-center">
              <div className="text-green-400 text-lg font-bold">₹{masterSignal.target_price.toFixed(2)}</div>
              <div className="text-xs text-gray-400">Target</div>
            </div>
            <div className="bg-gray-800 rounded-lg p-3 text-center">
              <div className="text-red-400 text-lg font-bold">₹{masterSignal.stop_loss.toFixed(2)}</div>
              <div className="text-xs text-gray-400">Stop Loss</div>
            </div>
            <div className="bg-gray-800 rounded-lg p-3 text-center">
              <div className="text-blue-400 text-lg font-bold">{masterSignal.risk_reward_ratio.toFixed(1)}:1</div>
              <div className="text-xs text-gray-400">Risk:Reward</div>
            </div>
          </div>
        )}
      </div>

      {/* Strategy Breakdown (if details are enabled) */}
      {showDetails && strategyBreakdown.length > 0 && (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
            <Activity className="w-5 h-5 mr-2 text-blue-400" />
            Strategy Breakdown
          </h3>
          
          <div className="space-y-3">
            {strategyBreakdown.map((strategy, index) => (
              <div key={index} className="flex items-center justify-between bg-gray-800 rounded-lg p-3">
                <div className="flex items-center space-x-3">
                  {strategy.signal === 'BUY' ? (
                    <CheckCircle className="w-4 h-4 text-green-400" />
                  ) : strategy.signal === 'SELL' ? (
                    <CheckCircle className="w-4 h-4 text-red-400" />
                  ) : (
                    <XCircle className="w-4 h-4 text-gray-400" />
                  )}
                  <span className="text-white capitalize">{strategy.name.replace('_', ' ')}</span>
                </div>
                
                <div className="flex items-center space-x-4">
                  <span 
                    className={`px-2 py-1 rounded text-xs font-semibold ${
                      strategy.signal === 'BUY' ? 'bg-green-900 text-green-400' :
                      strategy.signal === 'SELL' ? 'bg-red-900 text-red-400' :
                      'bg-gray-700 text-gray-400'
                    }`}
                  >
                    {strategy.signal}
                  </span>
                  <span className="text-blue-400 font-semibold">{formatPercentage(strategy.confidence)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default MasterSignalGenerator;
