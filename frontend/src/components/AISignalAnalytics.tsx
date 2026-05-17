import React, { useState, useEffect } from 'react';
import {
  Brain,
  TrendingUp,
  BarChart3,
  PieChart,
  Target,
  Activity,
  AlertCircle
} from 'lucide-react';

interface SignalAnalytics {
  signal_id: string;
  symbol: string;
  strategy: string;
  confidence_score: number;
  probability_distribution: {
    very_high: number;
    high: number;
    medium: number;
    low: number;
  };
  
  // AI Model Analysis
  model_ensemble: {
    primary_model: string;
    secondary_models: string[];
    ensemble_weight: number;
    prediction_variance: number;
  };
  
  // Feature Analysis
  feature_analysis: {
    [feature_name: string]: {
      value: number;
      importance: number;
      contribution: number;
      z_score: number;
    };
  };
  
  // Risk Assessment
  risk_metrics: {
    value_at_risk: number;
    expected_shortfall: number;
    max_adverse_excursion: number;
    correlation_risk: number;
    liquidity_risk: number;
  };
  
  // Market Context
  market_context: {
    volatility_regime: 'LOW' | 'NORMAL' | 'HIGH' | 'EXTREME';
    trend_strength: number;
    market_phase: 'TRENDING' | 'RANGING' | 'BREAKOUT' | 'REVERSAL';
    volume_profile: 'DISTRIBUTION' | 'ACCUMULATION' | 'NEUTRAL';
  };
  
  // Performance Prediction
  performance_forecast: {
    expected_return_1h: number;
    expected_return_4h: number;
    expected_return_1d: number;
    success_probability: number;
    time_to_target: number; // minutes
  };
}

interface BacktestResult {
  strategy_name: string;
  period: string;
  total_signals: number;
  profitable_signals: number;
  avg_return: number;
  max_return: number;
  min_return: number;
  sharpe_ratio: number;
  max_drawdown: number;
  win_rate: number;
  profit_factor: number;
  daily_returns: Array<{
    date: string;
    return: number;
    cumulative: number;
  }>;
}

const AISignalAnalytics: React.FC = () => {
  const [signalAnalytics, setSignalAnalytics] = useState<SignalAnalytics | null>(null);
  const [backtestResults, setBacktestResults] = useState<BacktestResult[]>([]);
  const [analysisMode, setAnalysisMode] = useState<'CURRENT' | 'HISTORICAL' | 'FORECAST'>('CURRENT');

  useEffect(() => {
    // Mock signal analytics data
    const mockAnalytics: SignalAnalytics = {
      signal_id: 'sig_001',
      symbol: 'NIFTY24JAN19800CE',
      strategy: 'Alpha158-MomentumBreakout',
      confidence_score: 87.4,
      probability_distribution: {
        very_high: 34,
        high: 31,
        medium: 24,
        low: 11
      },
      
      model_ensemble: {
        primary_model: 'XGBoost_v2.1.4',
        secondary_models: ['LSTM_v1.8', 'RandomForest_v1.2', 'CatBoost_v2.0'],
        ensemble_weight: 0.68,
        prediction_variance: 0.12
      },
      
      feature_analysis: {
        'rsi_divergence': {
          value: 32.5,
          importance: 0.23,
          contribution: 0.31,
          z_score: -2.1
        },
        'volume_breakout': {
          value: 2.8,
          importance: 0.19,
          contribution: 0.28,
          z_score: 3.4
        },
        'price_momentum': {
          value: 0.85,
          importance: 0.18,
          contribution: 0.22,
          z_score: 2.7
        },
        'volatility_regime': {
          value: 0.45,
          importance: 0.15,
          contribution: 0.12,
          z_score: 1.2
        },
        'market_structure': {
          value: 0.72,
          importance: 0.25,
          contribution: 0.35,
          z_score: 2.9
        }
      },
      
      risk_metrics: {
        value_at_risk: -4250.00,
        expected_shortfall: -6180.00,
        max_adverse_excursion: -2850.00,
        correlation_risk: 0.34,
        liquidity_risk: 0.12
      },
      
      market_context: {
        volatility_regime: 'NORMAL',
        trend_strength: 0.73,
        market_phase: 'BREAKOUT',
        volume_profile: 'ACCUMULATION'
      },
      
      performance_forecast: {
        expected_return_1h: 3.2,
        expected_return_4h: 8.7,
        expected_return_1d: 12.5,
        success_probability: 0.847,
        time_to_target: 47
      }
    };

    const mockBacktests: BacktestResult[] = [
      {
        strategy_name: 'Alpha158-MomentumBreakout',
        period: 'Last 30 Days',
        total_signals: 89,
        profitable_signals: 67,
        avg_return: 2.84,
        max_return: 15.2,
        min_return: -4.1,
        sharpe_ratio: 2.34,
        max_drawdown: -8.5,
        win_rate: 75.3,
        profit_factor: 2.1,
        daily_returns: [] // Would be populated with actual data
      },
      {
        strategy_name: 'VIX-MeanReversion',
        period: 'Last 30 Days',
        total_signals: 42,
        profitable_signals: 37,
        avg_return: 1.95,
        max_return: 12.8,
        min_return: -2.1,
        sharpe_ratio: 3.12,
        max_drawdown: -4.2,
        win_rate: 88.1,
        profit_factor: 3.4,
        daily_returns: []
      }
    ];

    setSignalAnalytics(mockAnalytics);
    setBacktestResults(mockBacktests);
  }, []);

  const getVolatilityColor = (regime: string) => {
    switch (regime) {
      case 'LOW': return 'text-green-400';
      case 'NORMAL': return 'text-blue-400';
      case 'HIGH': return 'text-orange-400';
      case 'EXTREME': return 'text-red-400';
      default: return 'text-gray-400';
    }
  };

  const getPhaseColor = (phase: string) => {
    switch (phase) {
      case 'TRENDING': return 'text-green-400';
      case 'BREAKOUT': return 'text-blue-400';
      case 'RANGING': return 'text-yellow-400';
      case 'REVERSAL': return 'text-purple-400';
      default: return 'text-gray-400';
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 0
    }).format(amount);
  };

  if (!signalAnalytics) {
    return (
      <div className="min-h-screen bg-gray-950 text-white p-6 flex items-center justify-center">
        <div className="text-center">
          <Brain className="w-12 h-12 text-blue-400 mx-auto mb-4 animate-pulse" />
          <p className="text-gray-400">Loading AI Signal Analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-950 text-white p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent mb-2">
          AI Signal Analytics
        </h1>
        <p className="text-gray-400">Deep analysis of algorithmic trading signals</p>
      </div>

      {/* Analysis Mode Selector */}
      <div className="flex items-center space-x-4 mb-6">
        <div className="flex bg-gray-800 rounded-lg border border-gray-600 overflow-hidden">
          {['CURRENT', 'HISTORICAL', 'FORECAST'].map((mode) => (
            <button
              key={mode}
              onClick={() => setAnalysisMode(mode as any)}
              className={`px-4 py-2 text-sm font-medium ${
                analysisMode === mode 
                  ? 'bg-blue-600 text-white' 
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              {mode}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* Main Signal Analysis */}
        <div className="xl:col-span-2 space-y-6">
          {/* Signal Overview */}
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-2xl font-bold">{signalAnalytics.symbol}</h2>
                <p className="text-gray-400">{signalAnalytics.strategy}</p>
              </div>
              <div className="text-right">
                <div className="text-3xl font-bold text-green-400">
                  {signalAnalytics.confidence_score}%
                </div>
                <div className="text-sm text-gray-400">AI Confidence</div>
              </div>
            </div>

            {/* Probability Distribution */}
            <div className="mb-6">
              <h3 className="text-lg font-semibold mb-3 flex items-center space-x-2">
                <PieChart className="w-5 h-5 text-blue-400" />
                <span>Probability Distribution</span>
              </h3>
              <div className="grid grid-cols-4 gap-4">
                {Object.entries(signalAnalytics.probability_distribution).map(([level, percentage]) => (
                  <div key={level} className="text-center">
                    <div className="text-2xl font-bold text-blue-400">{percentage}%</div>
                    <div className="text-xs text-gray-400 capitalize">{level.replace('_', ' ')}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Performance Forecast */}
            <div className="bg-gray-800 rounded-lg p-4">
              <h3 className="text-lg font-semibold mb-3 flex items-center space-x-2">
                <Target className="w-5 h-5 text-green-400" />
                <span>Performance Forecast</span>
              </h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <div className="text-lg font-bold text-green-400">
                    {signalAnalytics.performance_forecast.expected_return_1h}%
                  </div>
                  <div className="text-xs text-gray-400">1 Hour</div>
                </div>
                <div>
                  <div className="text-lg font-bold text-green-400">
                    {signalAnalytics.performance_forecast.expected_return_4h}%
                  </div>
                  <div className="text-xs text-gray-400">4 Hours</div>
                </div>
                <div>
                  <div className="text-lg font-bold text-green-400">
                    {signalAnalytics.performance_forecast.expected_return_1d}%
                  </div>
                  <div className="text-xs text-gray-400">1 Day</div>
                </div>
                <div>
                  <div className="text-lg font-bold text-blue-400">
                    {signalAnalytics.performance_forecast.time_to_target}m
                  </div>
                  <div className="text-xs text-gray-400">Time to Target</div>
                </div>
              </div>
            </div>
          </div>

          {/* Feature Analysis */}
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold mb-4 flex items-center space-x-2">
              <BarChart3 className="w-5 h-5 text-purple-400" />
              <span>Feature Analysis</span>
            </h3>

            <div className="space-y-4">
              {Object.entries(signalAnalytics.feature_analysis)
                .sort(([,a], [,b]) => b.contribution - a.contribution)
                .map(([feature, data]) => (
                  <div key={feature} className="bg-gray-800 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold capitalize">{feature.replace('_', ' ')}</span>
                      <span className="text-sm text-gray-400">Z-Score: {data.z_score}</span>
                    </div>
                    
                    <div className="grid grid-cols-3 gap-4 text-sm">
                      <div>
                        <div className="text-gray-400">Value</div>
                        <div className="font-semibold">{data.value}</div>
                      </div>
                      <div>
                        <div className="text-gray-400">Importance</div>
                        <div className="font-semibold text-blue-400">{(data.importance * 100).toFixed(1)}%</div>
                      </div>
                      <div>
                        <div className="text-gray-400">Contribution</div>
                        <div className="font-semibold text-green-400">{(data.contribution * 100).toFixed(1)}%</div>
                      </div>
                    </div>
                    
                    {/* Contribution Bar */}
                    <div className="mt-3">
                      <div className="w-full bg-gray-700 rounded-full h-2">
                        <div 
                          className="bg-gradient-to-r from-blue-500 to-green-500 h-2 rounded-full"
                          style={{ width: `${data.contribution * 100}%` }}
                        />
                      </div>
                    </div>
                  </div>
                ))}
            </div>
          </div>

          {/* AI Model Ensemble */}
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold mb-4 flex items-center space-x-2">
              <Brain className="w-5 h-5 text-blue-400" />
              <span>AI Model Ensemble</span>
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="font-semibold mb-3">Primary Model</h4>
                <div className="bg-gray-800 rounded-lg p-4">
                  <div className="text-lg font-bold text-blue-400 mb-1">
                    {signalAnalytics.model_ensemble.primary_model}
                  </div>
                  <div className="text-sm text-gray-400 mb-2">
                    Weight: {(signalAnalytics.model_ensemble.ensemble_weight * 100).toFixed(1)}%
                  </div>
                  <div className="text-sm text-gray-400">
                    Variance: {signalAnalytics.model_ensemble.prediction_variance.toFixed(3)}
                  </div>
                </div>
              </div>

              <div>
                <h4 className="font-semibold mb-3">Secondary Models</h4>
                <div className="space-y-2">
                  {signalAnalytics.model_ensemble.secondary_models.map((model, index) => (
                    <div key={index} className="bg-gray-800 rounded p-3 text-sm">
                      <div className="font-medium">{model}</div>
                      <div className="text-gray-400 text-xs">
                        Weight: {((1 - signalAnalytics.model_ensemble.ensemble_weight) / signalAnalytics.model_ensemble.secondary_models.length * 100).toFixed(1)}%
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Market Context */}
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold mb-4 flex items-center space-x-2">
              <Activity className="w-5 h-5 text-green-400" />
              <span>Market Context</span>
            </h3>

            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-gray-400">Volatility Regime</span>
                <span className={`font-semibold ${getVolatilityColor(signalAnalytics.market_context.volatility_regime)}`}>
                  {signalAnalytics.market_context.volatility_regime}
                </span>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-gray-400">Market Phase</span>
                <span className={`font-semibold ${getPhaseColor(signalAnalytics.market_context.market_phase)}`}>
                  {signalAnalytics.market_context.market_phase}
                </span>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-gray-400">Trend Strength</span>
                <span className="font-semibold text-blue-400">
                  {(signalAnalytics.market_context.trend_strength * 100).toFixed(0)}%
                </span>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-gray-400">Volume Profile</span>
                <span className="font-semibold text-purple-400">
                  {signalAnalytics.market_context.volume_profile}
                </span>
              </div>
            </div>
          </div>

          {/* Risk Metrics */}
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold mb-4 flex items-center space-x-2">
              <AlertCircle className="w-5 h-5 text-red-400" />
              <span>Risk Assessment</span>
            </h3>

            <div className="space-y-4">
              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-gray-400 text-sm">Value at Risk (95%)</span>
                  <span className="text-red-400 font-semibold">
                    {formatCurrency(signalAnalytics.risk_metrics.value_at_risk)}
                  </span>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-gray-400 text-sm">Expected Shortfall</span>
                  <span className="text-red-400 font-semibold">
                    {formatCurrency(signalAnalytics.risk_metrics.expected_shortfall)}
                  </span>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-gray-400 text-sm">Max Adverse Excursion</span>
                  <span className="text-orange-400 font-semibold">
                    {formatCurrency(signalAnalytics.risk_metrics.max_adverse_excursion)}
                  </span>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-gray-400 text-sm">Correlation Risk</span>
                  <span className="text-yellow-400 font-semibold">
                    {(signalAnalytics.risk_metrics.correlation_risk * 100).toFixed(1)}%
                  </span>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-gray-400 text-sm">Liquidity Risk</span>
                  <span className="text-blue-400 font-semibold">
                    {(signalAnalytics.risk_metrics.liquidity_risk * 100).toFixed(1)}%
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Strategy Backtest Results */}
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold mb-4 flex items-center space-x-2">
              <TrendingUp className="w-5 h-5 text-green-400" />
              <span>Backtest Results</span>
            </h3>

            <div className="space-y-4">
              {backtestResults.map((result, index) => (
                <div key={index} className="bg-gray-800 rounded-lg p-4">
                  <div className="font-semibold mb-2">{result.strategy_name}</div>
                  <div className="text-xs text-gray-400 mb-3">{result.period}</div>
                  
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    <div>
                      <span className="text-gray-400">Win Rate:</span>
                      <span className="text-green-400 ml-1 font-semibold">{result.win_rate}%</span>
                    </div>
                    <div>
                      <span className="text-gray-400">Sharpe:</span>
                      <span className="text-blue-400 ml-1 font-semibold">{result.sharpe_ratio}</span>
                    </div>
                    <div>
                      <span className="text-gray-400">Avg Return:</span>
                      <span className="text-green-400 ml-1 font-semibold">{result.avg_return}%</span>
                    </div>
                    <div>
                      <span className="text-gray-400">Max DD:</span>
                      <span className="text-red-400 ml-1 font-semibold">{result.max_drawdown}%</span>
                    </div>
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

export default AISignalAnalytics;
