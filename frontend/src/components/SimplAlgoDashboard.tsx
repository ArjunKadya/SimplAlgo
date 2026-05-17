import React, { useState, useEffect } from 'react';
import { Brain, Zap, Target, TrendingUp, Activity, AlertTriangle, Play, Pause, Settings } from 'lucide-react';

// Core SimplAlgo Types - AI-First Design
interface AISignal {
  id: string;
  symbol: string;
  strategy: string;
  action: 'BUY' | 'SELL' | 'HOLD';
  confidence: number; // 0-100
  entry_price: number;
  target_price: number;
  stop_loss: number;
  risk_reward_ratio: number;
  probability_score: number;
  signal_strength: 'WEAK' | 'MODERATE' | 'STRONG' | 'VERY_STRONG';
  timeframe: string;
  generated_at: Date;
  expires_at: Date;
  reason: string;
  technical_indicators: {
    rsi: number;
    macd: number;
    bollinger_position: number;
    volume_profile: string;
  };
}

interface StrategyPerformance {
  strategy_name: string;
  active: boolean;
  total_signals: number;
  successful_signals: number;
  win_rate: number;
  avg_profit: number;
  max_drawdown: number;
  current_positions: number;
  last_signal: Date;
}

interface AutomationStatus {
  enabled: boolean;
  active_strategies: number;
  capital_allocated: number;
  risk_limit: number;
  daily_pnl: number;
  positions_count: number;
}

const SimplAlgoDashboard: React.FC = () => {
  const [aiSignals, setAiSignals] = useState<AISignal[]>([]);
  const [strategies, setStrategies] = useState<StrategyPerformance[]>([]);
  const [automation, setAutomation] = useState<AutomationStatus>({
    enabled: false,
    active_strategies: 0,
    capital_allocated: 0,
    risk_limit: 0,
    daily_pnl: 0,
    positions_count: 0
  });
  const [selectedTimeframe, setSelectedTimeframe] = useState('5m');

  useEffect(() => {
    // Fetch real data from backend API
    const fetchData = async () => {
      try {
        // Fetch ML predictions for NIFTY and BANKNIFTY
        const niftyMLResponse = await fetch('/api/v3/quant/ml-predictions?instrument_token=256265');
        const bankniftyMLResponse = await fetch('/api/v3/quant/ml-predictions?instrument_token=260105');
        
        const signals: AISignal[] = [];
        
        if (niftyMLResponse.ok) {
          const niftyData = await niftyMLResponse.json();
          console.log('Fetched NIFTY ML predictions:', niftyData);
          
          if (niftyData.status === 'success') {
            const pred = niftyData.data.predictions;
            signals.push({
              id: `ml_nifty_${Date.now()}`,
              symbol: 'NIFTY',
              strategy: 'ML-Ensemble-Prediction',
              action: pred.direction.predicted_direction === 'bullish' ? 'BUY' : 'SELL',
              confidence: Math.round(pred.direction.confidence * 100),
              entry_price: pred.price_target.expected_price,
              target_price: pred.price_target.upper_bound,
              stop_loss: pred.price_target.lower_bound,
              risk_reward_ratio: ((pred.price_target.upper_bound - pred.price_target.expected_price) / 
                                (pred.price_target.expected_price - pred.price_target.lower_bound)),
              probability_score: Math.round(pred.direction.bullish_probability * 100),
              signal_strength: pred.direction.confidence > 0.8 ? 'VERY_STRONG' : 'STRONG',
              timeframe: '5D',
              generated_at: new Date(niftyData.data.timestamp),
              expires_at: new Date(Date.now() + 5 * 24 * 60 * 60 * 1000), // 5 days
              reason: `ML Ensemble Prediction: ${pred.direction.predicted_direction} direction with ${Math.round(pred.direction.confidence * 100)}% confidence. Model accuracy: ${Math.round(niftyData.data.model_accuracy * 100)}%`,
              technical_indicators: {
                rsi: 50,
                macd: 0,
                bollinger_position: 0.5,
                volume_profile: `VOLATILITY_${pred.price_target.volatility_forecast.toFixed(1)}`
              }
            });
          }
        }

        if (bankniftyMLResponse.ok) {
          const bankniftyData = await bankniftyMLResponse.json();
          console.log('Fetched BANKNIFTY ML predictions:', bankniftyData);
          
          if (bankniftyData.status === 'success') {
            const pred = bankniftyData.data.predictions;
            signals.push({
              id: `ml_banknifty_${Date.now()}`,
              symbol: 'BANKNIFTY',
              strategy: 'ML-Ensemble-Prediction',
              action: pred.direction.predicted_direction === 'bullish' ? 'BUY' : 'SELL',
              confidence: Math.round(pred.direction.confidence * 100),
              entry_price: pred.price_target.expected_price,
              target_price: pred.price_target.upper_bound,
              stop_loss: pred.price_target.lower_bound,
              risk_reward_ratio: ((pred.price_target.upper_bound - pred.price_target.expected_price) / 
                                (pred.price_target.expected_price - pred.price_target.lower_bound)),
              probability_score: Math.round(pred.direction.bullish_probability * 100),
              signal_strength: pred.direction.confidence > 0.8 ? 'VERY_STRONG' : 'STRONG',
              timeframe: '5D',
              generated_at: new Date(bankniftyData.data.timestamp),
              expires_at: new Date(Date.now() + 5 * 24 * 60 * 60 * 1000), // 5 days
              reason: `ML Ensemble Prediction: ${pred.direction.predicted_direction} direction with ${Math.round(pred.direction.confidence * 100)}% confidence. Model accuracy: ${Math.round(bankniftyData.data.model_accuracy * 100)}%`,
              technical_indicators: {
                rsi: 50,
                macd: 0,
                bollinger_position: 0.5,
                volume_profile: `VOLATILITY_${pred.price_target.volatility_forecast.toFixed(1)}`
              }
            });
          }
        }
        
        // Also fetch alerts as backup signals
        const alertsResponse = await fetch('/api/v3/alerts');
        if (alertsResponse.ok) {
          const alertsData = await alertsResponse.json();
          console.log('Fetched alerts from backend:', alertsData);
          
          alertsData.data?.forEach((alert: any) => {
            signals.push({
              id: `alert_${alert.id}`,
              symbol: alert.symbol,
              strategy: 'Price-Alert-System',
              action: alert.condition?.includes('above') ? 'BUY' : 'SELL',
              confidence: 75,
              entry_price: alert.value || 0,
              target_price: alert.value * (alert.condition?.includes('above') ? 1.02 : 0.98) || 0,
              stop_loss: alert.value * (alert.condition?.includes('above') ? 0.98 : 1.02) || 0,
              risk_reward_ratio: 2.0,
              probability_score: 75,
              signal_strength: 'MODERATE',
              timeframe: '1D',
              generated_at: new Date(alert.created_at || Date.now()),
              expires_at: new Date(Date.now() + 24 * 60 * 60 * 1000),
              reason: `Price Alert: ${alert.condition} ${alert.value}`,
              technical_indicators: {
                rsi: 50,
                macd: 0,
                bollinger_position: 0.5,
                volume_profile: 'NORMAL'
              }
            });
          });
        }
        
        setAiSignals(signals);
        
      } catch (error) {
        console.error('Error fetching data from backend:', error);
        // Keep empty array on error
        setAiSignals([]);
      }

      try {
        // Fetch strategy performance from backend
        const strategyResponse = await fetch('/api/v3/strategy/performance');
        if (strategyResponse.ok) {
          const strategyData = await strategyResponse.json();
          console.log('Fetched strategy performance:', strategyData);
          setStrategies(strategyData.data || []);
        }
      } catch (error) {
        console.error('Error fetching strategy performance:', error);
        setStrategies([]);
      }
    };

    fetchData();

    // Set automation mock data  
    setAutomation({
      enabled: true,
      active_strategies: 2,
      capital_allocated: 250000,
      risk_limit: 15000,
      daily_pnl: 8750.50,
      positions_count: 5
    });

    // Set up polling for real-time updates
    const interval = setInterval(fetchData, 30000); // Refresh every 30 seconds
    
    return () => clearInterval(interval);
  }, []);

  const getSignalColor = (strength: string) => {
    switch (strength) {
      case 'VERY_STRONG': return 'bg-green-900 text-green-300 border-green-500';
      case 'STRONG': return 'bg-blue-900 text-blue-300 border-blue-500';
      case 'MODERATE': return 'bg-yellow-900 text-yellow-300 border-yellow-500';
      case 'WEAK': return 'bg-gray-700 text-gray-300 border-gray-500';
      default: return 'bg-gray-700 text-gray-300 border-gray-500';
    }
  };

  const getActionColor = (action: string) => {
    switch (action) {
      case 'BUY': return 'bg-green-600 text-white';
      case 'SELL': return 'bg-red-600 text-white';
      case 'HOLD': return 'bg-yellow-600 text-white';
      default: return 'bg-gray-600 text-white';
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 0
    }).format(amount);
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white p-6">
      {/* SimplAlgo Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-green-400 to-blue-500 bg-clip-text text-transparent">
              SimplAlgo AI
            </h1>
            <p className="text-gray-400 mt-2">Algorithmic Trading Intelligence Platform</p>
          </div>
          
          {/* Automation Control */}
          <div className="flex items-center space-x-4">
            <div className={`flex items-center space-x-2 px-4 py-2 rounded-lg ${
              automation.enabled ? 'bg-green-900 border border-green-500' : 'bg-red-900 border border-red-500'
            }`}>
              {automation.enabled ? (
                <Play className="w-5 h-5 text-green-400" />
              ) : (
                <Pause className="w-5 h-5 text-red-400" />
              )}
              <span className="font-semibold">
                Auto Trading: {automation.enabled ? 'ACTIVE' : 'PAUSED'}
              </span>
            </div>
            <button className="p-2 bg-gray-800 hover:bg-gray-700 rounded-lg border border-gray-600">
              <Settings className="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-400 text-sm">Daily P&L</p>
              <p className={`text-3xl font-bold ${automation.daily_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                {formatCurrency(automation.daily_pnl)}
              </p>
            </div>
            <TrendingUp className="w-8 h-8 text-green-400" />
          </div>
        </div>

        <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-400 text-sm">Active Signals</p>
              <p className="text-3xl font-bold text-blue-400">{aiSignals.length}</p>
            </div>
            <Brain className="w-8 h-8 text-blue-400" />
          </div>
        </div>

        <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-400 text-sm">Active Strategies</p>
              <p className="text-3xl font-bold text-purple-400">{automation.active_strategies}</p>
            </div>
            <Zap className="w-8 h-8 text-purple-400" />
          </div>
        </div>

        <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-400 text-sm">Risk Utilization</p>
              <p className="text-3xl font-bold text-orange-400">
                {((automation.daily_pnl / automation.risk_limit) * 100).toFixed(1)}%
              </p>
            </div>
            <AlertTriangle className="w-8 h-8 text-orange-400" />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* AI Signals - Primary Focus */}
        <div className="lg:col-span-2">
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold flex items-center space-x-2">
                <Brain className="w-6 h-6 text-blue-400" />
                <span>Live AI Signals</span>
              </h2>
              <select 
                value={selectedTimeframe}
                onChange={(e) => setSelectedTimeframe(e.target.value)}
                className="bg-gray-800 border border-gray-600 rounded px-3 py-1 text-sm"
              >
                <option value="1m">1 Min</option>
                <option value="5m">5 Min</option>
                <option value="15m">15 Min</option>
                <option value="1h">1 Hour</option>
              </select>
            </div>

            <div className="space-y-4">
              {aiSignals.map((signal) => (
                <div 
                  key={signal.id} 
                  className={`border-2 rounded-xl p-6 ${getSignalColor(signal.signal_strength)}`}
                >
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      <span className={`px-3 py-1 rounded-full text-sm font-bold ${getActionColor(signal.action)}`}>
                        {signal.action}
                      </span>
                      <span className="font-bold text-lg">{signal.symbol}</span>
                      <span className="text-sm bg-gray-800 px-2 py-1 rounded">
                        {signal.strategy}
                      </span>
                    </div>
                    <div className="text-right">
                      <div className="text-sm text-gray-400">Confidence</div>
                      <div className="text-2xl font-bold">{signal.confidence}%</div>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                    <div>
                      <div className="text-xs text-gray-400">Entry</div>
                      <div className="font-semibold">₹{signal.entry_price}</div>
                    </div>
                    <div>
                      <div className="text-xs text-gray-400">Target</div>
                      <div className="font-semibold text-green-400">₹{signal.target_price}</div>
                    </div>
                    <div>
                      <div className="text-xs text-gray-400">Stop Loss</div>
                      <div className="font-semibold text-red-400">₹{signal.stop_loss}</div>
                    </div>
                    <div>
                      <div className="text-xs text-gray-400">R:R</div>
                      <div className="font-semibold">1:{signal.risk_reward_ratio}</div>
                    </div>
                  </div>

                  <div className="bg-gray-800 rounded-lg p-3 mb-4">
                    <div className="text-sm font-medium mb-2">AI Analysis:</div>
                    <div className="text-sm text-gray-300">{signal.reason}</div>
                  </div>

                  <div className="flex items-center justify-between text-xs">
                    <div className="flex space-x-4">
                      <span>RSI: {signal.technical_indicators.rsi}</span>
                      <span>MACD: {signal.technical_indicators.macd}</span>
                      <span>BB: {(signal.technical_indicators.bollinger_position * 100).toFixed(0)}%</span>
                    </div>
                    <div className="text-gray-400">
                      Expires: {signal.expires_at.toLocaleTimeString()}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Strategy Performance */}
        <div className="space-y-6">
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold mb-4 flex items-center space-x-2">
              <Target className="w-5 h-5 text-green-400" />
              <span>Strategy Performance</span>
            </h3>

            <div className="space-y-4">
              {strategies.map((strategy, index) => (
                <div key={index} className="bg-gray-800 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-semibold text-sm">{strategy.strategy_name}</span>
                    <div className={`w-2 h-2 rounded-full ${strategy.active ? 'bg-green-400' : 'bg-gray-500'}`} />
                  </div>
                  
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    <div>
                      <span className="text-gray-400">Win Rate:</span>
                      <span className="text-green-400 ml-1 font-semibold">{strategy.win_rate}%</span>
                    </div>
                    <div>
                      <span className="text-gray-400">Signals:</span>
                      <span className="text-blue-400 ml-1 font-semibold">{strategy.total_signals}</span>
                    </div>
                    <div>
                      <span className="text-gray-400">Avg Profit:</span>
                      <span className="text-green-400 ml-1 font-semibold">₹{strategy.avg_profit}</span>
                    </div>
                    <div>
                      <span className="text-gray-400">Positions:</span>
                      <span className="text-yellow-400 ml-1 font-semibold">{strategy.current_positions}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Real-time System Status */}
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold mb-4 flex items-center space-x-2">
              <Activity className="w-5 h-5 text-blue-400" />
              <span>System Status</span>
            </h3>

            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-400">Market Data Feed</span>
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
                  <span className="text-green-400 text-sm">Live</span>
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-400">AI Engine</span>
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
                  <span className="text-green-400 text-sm">Processing</span>
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-400">Order Execution</span>
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
                  <span className="text-green-400 text-sm">Ready</span>
                </div>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-400">Risk Monitor</span>
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-yellow-400 rounded-full animate-pulse" />
                  <span className="text-yellow-400 text-sm">Monitoring</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SimplAlgoDashboard;
