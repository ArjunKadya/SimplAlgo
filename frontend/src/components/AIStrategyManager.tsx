import React, { useState, useEffect } from 'react';
import { 
  Brain, 
  Settings, 
  Zap
} from 'lucide-react';

interface AlgorithmicStrategy {
  id: string;
  name: string;
  description: string;
  category: 'MOMENTUM' | 'MEAN_REVERSION' | 'VOLATILITY' | 'ARBITRAGE' | 'ML_ENSEMBLE';
  status: 'ACTIVE' | 'PAUSED' | 'STOPPED' | 'BACKTESTING';
  
  // Performance Metrics
  performance: {
    total_trades: number;
    winning_trades: number;
    losing_trades: number;
    win_rate: number;
    avg_profit_per_trade: number;
    max_profit: number;
    max_loss: number;
    sharpe_ratio: number;
    max_drawdown: number;
    current_drawdown: number;
  };
  
  // Risk Parameters
  risk_params: {
    max_position_size: number;
    stop_loss_pct: number;
    take_profit_pct: number;
    max_daily_loss: number;
    correlation_limit: number;
  };
  
  // Real-time Status
  current_signals: number;
  active_positions: number;
  allocated_capital: number;
  last_signal_time: Date;
  
  // AI Configuration
  ai_config: {
    confidence_threshold: number;
    signal_filters: string[];
    ml_model_version: string;
    feature_importance: { [key: string]: number };
  };
}

interface StrategySignal {
  strategy_id: string;
  strategy_name: string;
  symbol: string;
  signal_type: 'ENTRY' | 'EXIT' | 'ADJUST';
  action: 'BUY' | 'SELL' | 'HOLD';
  confidence: number;
  probability: number;
  expected_return: number;
  risk_score: number;
  timeframe: string;
  generated_at: Date;
  ai_reasoning: string;
}

const AIStrategyManager: React.FC = () => {
  const [strategies, setStrategies] = useState<AlgorithmicStrategy[]>([]);
  const [recentSignals, setRecentSignals] = useState<StrategySignal[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const [viewMode, setViewMode] = useState<'GRID' | 'LIST'>('GRID');

  useEffect(() => {
    // Mock AI strategies data
    const mockStrategies: AlgorithmicStrategy[] = [
      {
        id: 'strat_001',
        name: 'Alpha158 ML Momentum',
        description: 'Machine learning ensemble combining 158 technical features with momentum signals',
        category: 'ML_ENSEMBLE',
        status: 'ACTIVE',
        performance: {
          total_trades: 342,
          winning_trades: 267,
          losing_trades: 75,
          win_rate: 78.1,
          avg_profit_per_trade: 2847.50,
          max_profit: 15420.00,
          max_loss: -4250.00,
          sharpe_ratio: 2.34,
          max_drawdown: -8.5,
          current_drawdown: -2.1
        },
        risk_params: {
          max_position_size: 50000,
          stop_loss_pct: 3.5,
          take_profit_pct: 8.0,
          max_daily_loss: 15000,
          correlation_limit: 0.7
        },
        current_signals: 3,
        active_positions: 5,
        allocated_capital: 185000,
        last_signal_time: new Date(),
        ai_config: {
          confidence_threshold: 75,
          signal_filters: ['volume_confirmation', 'trend_alignment', 'volatility_check'],
          ml_model_version: 'v2.1.4',
          feature_importance: {
            'rsi_divergence': 0.23,
            'volume_profile': 0.19,
            'price_momentum': 0.18,
            'volatility_regime': 0.15,
            'market_structure': 0.25
          }
        }
      },
      {
        id: 'strat_002',
        name: 'VIX Spike Mean Reversion',
        description: 'Exploits volatility spikes using VIX term structure and options flow',
        category: 'MEAN_REVERSION',
        status: 'ACTIVE',
        performance: {
          total_trades: 156,
          winning_trades: 139,
          losing_trades: 17,
          win_rate: 89.1,
          avg_profit_per_trade: 1950.25,
          max_profit: 12850.00,
          max_loss: -2100.00,
          sharpe_ratio: 3.12,
          max_drawdown: -4.2,
          current_drawdown: 0.0
        },
        risk_params: {
          max_position_size: 75000,
          stop_loss_pct: 2.5,
          take_profit_pct: 6.5,
          max_daily_loss: 10000,
          correlation_limit: 0.5
        },
        current_signals: 2,
        active_positions: 3,
        allocated_capital: 125000,
        last_signal_time: new Date(Date.now() - 5 * 60 * 1000),
        ai_config: {
          confidence_threshold: 80,
          signal_filters: ['vix_term_structure', 'options_flow', 'sentiment_extreme'],
          ml_model_version: 'v1.8.2',
          feature_importance: {
            'vix_contango': 0.35,
            'put_call_ratio': 0.25,
            'dealer_gamma': 0.20,
            'term_structure': 0.20
          }
        }
      },
      {
        id: 'strat_003',
        name: 'Intraday Volatility Arbitrage',
        description: 'Statistical arbitrage between realized and implied volatility',
        category: 'ARBITRAGE',
        status: 'BACKTESTING',
        performance: {
          total_trades: 89,
          winning_trades: 67,
          losing_trades: 22,
          win_rate: 75.3,
          avg_profit_per_trade: 3250.00,
          max_profit: 18500.00,
          max_loss: -3400.00,
          sharpe_ratio: 2.78,
          max_drawdown: -6.8,
          current_drawdown: 0.0
        },
        risk_params: {
          max_position_size: 100000,
          stop_loss_pct: 4.0,
          take_profit_pct: 10.0,
          max_daily_loss: 20000,
          correlation_limit: 0.3
        },
        current_signals: 0,
        active_positions: 0,
        allocated_capital: 0,
        last_signal_time: new Date(Date.now() - 45 * 60 * 1000),
        ai_config: {
          confidence_threshold: 85,
          signal_filters: ['volatility_regime', 'liquidity_check', 'correlation_break'],
          ml_model_version: 'v1.5.1',
          feature_importance: {
            'realized_vs_implied': 0.40,
            'volatility_skew': 0.30,
            'liquidity_premium': 0.30
          }
        }
      }
    ];

    const mockSignals: StrategySignal[] = [
      {
        strategy_id: 'strat_001',
        strategy_name: 'Alpha158 ML Momentum',
        symbol: 'NIFTY24JAN19800CE',
        signal_type: 'ENTRY',
        action: 'BUY',
        confidence: 87,
        probability: 84,
        expected_return: 12.5,
        risk_score: 3.2,
        timeframe: '5m',
        generated_at: new Date(),
        ai_reasoning: 'Strong momentum convergence with ML confidence 87%. RSI divergence + volume breakout pattern detected.'
      },
      {
        strategy_id: 'strat_002',
        strategy_name: 'VIX Spike Mean Reversion',
        symbol: 'BANKNIFTY24JAN44200PE',
        signal_type: 'ENTRY',
        action: 'SELL',
        confidence: 92,
        probability: 89,
        expected_return: 8.7,
        risk_score: 2.1,
        timeframe: '15m',
        generated_at: new Date(Date.now() - 2 * 60 * 1000),
        ai_reasoning: 'VIX spike above 95th percentile with extreme put/call ratio. High probability mean reversion setup.'
      }
    ];

    setStrategies(mockStrategies);
    setRecentSignals(mockSignals);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'ACTIVE': return 'bg-green-900 text-green-300 border-green-500';
      case 'PAUSED': return 'bg-yellow-900 text-yellow-300 border-yellow-500';
      case 'STOPPED': return 'bg-red-900 text-red-300 border-red-500';
      case 'BACKTESTING': return 'bg-blue-900 text-blue-300 border-blue-500';
      default: return 'bg-gray-700 text-gray-300 border-gray-500';
    }
  };

  const getCategoryColor = (category: string) => {
    switch (category) {
      case 'ML_ENSEMBLE': return 'bg-purple-600';
      case 'MOMENTUM': return 'bg-green-600';
      case 'MEAN_REVERSION': return 'bg-blue-600';
      case 'VOLATILITY': return 'bg-orange-600';
      case 'ARBITRAGE': return 'bg-pink-600';
      default: return 'bg-gray-600';
    }
  };

  const filteredStrategies = selectedCategory === 'ALL' 
    ? strategies 
    : strategies.filter(s => s.category === selectedCategory);

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 0
    }).format(amount);
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-400 to-blue-500 bg-clip-text text-transparent mb-2">
          AI Strategy Manager
        </h1>
        <p className="text-gray-400">Monitor and optimize algorithmic trading strategies</p>
      </div>

      {/* Controls */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-4">
          <select 
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="bg-gray-800 border border-gray-600 rounded-lg px-4 py-2"
          >
            <option value="ALL">All Categories</option>
            <option value="ML_ENSEMBLE">ML Ensemble</option>
            <option value="MOMENTUM">Momentum</option>
            <option value="MEAN_REVERSION">Mean Reversion</option>
            <option value="VOLATILITY">Volatility</option>
            <option value="ARBITRAGE">Arbitrage</option>
          </select>
          
          <div className="flex items-center bg-gray-800 rounded-lg border border-gray-600">
            <button
              onClick={() => setViewMode('GRID')}
              className={`px-3 py-2 rounded-l-lg ${viewMode === 'GRID' ? 'bg-blue-600' : ''}`}
            >
              Grid
            </button>
            <button
              onClick={() => setViewMode('LIST')}
              className={`px-3 py-2 rounded-r-lg ${viewMode === 'LIST' ? 'bg-blue-600' : ''}`}
            >
              List
            </button>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <div className="flex items-center space-x-1 text-sm">
            <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
            <span className="text-green-400">AI Engine: Active</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Strategy Cards */}
        <div className="lg:col-span-3">
          <div className={`grid gap-6 ${viewMode === 'GRID' ? 'grid-cols-1 xl:grid-cols-2' : 'grid-cols-1'}`}>
            {filteredStrategies.map((strategy) => (
              <div key={strategy.id} className="bg-gray-900 rounded-xl p-6 border border-gray-800">
                {/* Strategy Header */}
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <div className="flex items-center space-x-3 mb-2">
                      <h3 className="text-xl font-bold">{strategy.name}</h3>
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getCategoryColor(strategy.category)}`}>
                        {strategy.category.replace('_', ' ')}
                      </span>
                    </div>
                    <p className="text-gray-400 text-sm">{strategy.description}</p>
                  </div>
                  
                  <div className="flex flex-col items-end space-y-2">
                    <div className={`px-3 py-1 rounded-lg border text-sm font-semibold ${getStatusColor(strategy.status)}`}>
                      {strategy.status}
                    </div>
                    <button className="p-2 bg-gray-800 hover:bg-gray-700 rounded-lg">
                      <Settings className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                {/* Performance Metrics */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-green-400">{strategy.performance.win_rate}%</div>
                    <div className="text-xs text-gray-400">Win Rate</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-400">{strategy.performance.total_trades}</div>
                    <div className="text-xs text-gray-400">Total Trades</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-purple-400">{strategy.performance.sharpe_ratio}</div>
                    <div className="text-xs text-gray-400">Sharpe Ratio</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-orange-400">{strategy.performance.max_drawdown}%</div>
                    <div className="text-xs text-gray-400">Max DD</div>
                  </div>
                </div>

                {/* Real-time Status */}
                <div className="bg-gray-800 rounded-lg p-4 mb-4">
                  <div className="grid grid-cols-3 gap-4">
                    <div>
                      <div className="text-sm text-gray-400">Active Signals</div>
                      <div className="text-lg font-semibold">{strategy.current_signals}</div>
                    </div>
                    <div>
                      <div className="text-sm text-gray-400">Positions</div>
                      <div className="text-lg font-semibold">{strategy.active_positions}</div>
                    </div>
                    <div>
                      <div className="text-sm text-gray-400">Capital</div>
                      <div className="text-lg font-semibold">{formatCurrency(strategy.allocated_capital)}</div>
                    </div>
                  </div>
                </div>

                {/* AI Configuration */}
                <div className="bg-gray-800 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-sm font-semibold flex items-center space-x-1">
                      <Brain className="w-4 h-4" />
                      <span>AI Configuration</span>
                    </span>
                    <span className="text-xs text-gray-400">Model: {strategy.ai_config.ml_model_version}</span>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-3 text-xs">
                    <div>
                      <span className="text-gray-400">Confidence Threshold:</span>
                      <span className="text-green-400 ml-1 font-semibold">{strategy.ai_config.confidence_threshold}%</span>
                    </div>
                    <div>
                      <span className="text-gray-400">Active Filters:</span>
                      <span className="text-blue-400 ml-1 font-semibold">{strategy.ai_config.signal_filters.length}</span>
                    </div>
                  </div>

                  {/* Feature Importance */}
                  <div className="mt-3">
                    <div className="text-xs text-gray-400 mb-2">Top Features:</div>
                    <div className="space-y-1">
                      {Object.entries(strategy.ai_config.feature_importance)
                        .sort(([,a], [,b]) => b - a)
                        .slice(0, 3)
                        .map(([feature, importance]) => (
                          <div key={feature} className="flex items-center justify-between text-xs">
                            <span className="text-gray-300">{feature.replace('_', ' ')}</span>
                            <div className="flex items-center space-x-2">
                              <div className="w-16 bg-gray-700 rounded-full h-1">
                                <div 
                                  className="bg-blue-400 h-1 rounded-full"
                                  style={{ width: `${importance * 100}%` }}
                                />
                              </div>
                              <span className="text-blue-400">{(importance * 100).toFixed(0)}%</span>
                            </div>
                          </div>
                        ))}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Recent AI Signals */}
        <div className="space-y-6">
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold mb-4 flex items-center space-x-2">
              <Zap className="w-5 h-5 text-yellow-400" />
              <span>Recent AI Signals</span>
            </h3>

            <div className="space-y-4">
              {recentSignals.map((signal, index) => (
                <div key={index} className="bg-gray-800 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-semibold text-sm">{signal.symbol}</span>
                    <span className={`px-2 py-1 rounded text-xs font-bold ${
                      signal.action === 'BUY' ? 'bg-green-600' : 'bg-red-600'
                    }`}>
                      {signal.action}
                    </span>
                  </div>
                  
                  <div className="text-xs text-gray-400 mb-2">{signal.strategy_name}</div>
                  
                  <div className="grid grid-cols-2 gap-2 text-xs mb-3">
                    <div>
                      <span className="text-gray-400">Confidence:</span>
                      <span className="text-green-400 ml-1 font-semibold">{signal.confidence}%</span>
                    </div>
                    <div>
                      <span className="text-gray-400">Expected:</span>
                      <span className="text-blue-400 ml-1 font-semibold">{signal.expected_return}%</span>
                    </div>
                  </div>

                  <div className="bg-gray-700 rounded p-2 text-xs">
                    <div className="text-gray-300">{signal.ai_reasoning}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AIStrategyManager;
