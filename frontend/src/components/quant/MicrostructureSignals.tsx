import React, { useState, useEffect, useCallback } from 'react';
import { 
  TrendingUp, 
  TrendingDown, 
  Activity, 
  Target, 
  Zap, 
  AlertTriangle,
  CheckCircle,
  Clock,
  BarChart3
} from 'lucide-react';

// Types for signal data
interface MicrostructureSignal {
  instrument_token: number;
  timestamp: string;
  signal_strength: number;
  bias: 'bullish' | 'bearish' | 'neutral';
  confidence: number;
  liquidity_pressure: number;
  vwap_momentum: number;
  trade_imbalance: number;
  obi_weighted: number;
  interpretation: string;
  alerts: string[];
}

interface SignalHistory {
  timestamp: string;
  signal: number;
  accuracy: number;
}

const MicrostructureSignals: React.FC = () => {
  const [selectedInstrument, setSelectedInstrument] = useState<number>(256265); // NIFTY
  const [signals, setSignals] = useState<MicrostructureSignal | null>(null);
  const [signalHistory, setSignalHistory] = useState<SignalHistory[]>([]);
  const [isAnalysisActive, setIsAnalysisActive] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Available instruments
  const instruments = [
    { token: 256265, symbol: 'NIFTY', name: 'NIFTY 50' },
    { token: 260105, symbol: 'BANKNIFTY', name: 'BANK NIFTY' },
    { token: 264969, symbol: 'FINNIFTY', name: 'NIFTY FINANCIAL' },
  ];

  // Fetch historical signals from database
  const fetchHistoricalSignals = useCallback(async () => {
    try {
      const response = await fetch(`/api/v3/signals/microstructure?instrument_token=${selectedInstrument}&limit=50`);
      if (response.ok) {
        const data = await response.json();
        if (data.signals && data.signals.length > 0) {
          // Update signal history with database data
          const historicalData = data.signals.map((signal: any) => ({
            timestamp: signal.timestamp,
            signal: signal.signal_strength,
            accuracy: signal.confidence
          }));
          setSignalHistory(historicalData.slice(-10)); // Keep last 10
        }
      }
    } catch (err) {
      console.error('Failed to fetch historical signals:', err);
    }
  }, [selectedInstrument]);

  // Fetch microstructure signals
  const fetchSignals = useCallback(async () => {
    setError(null);
    
    try {
      const response = await fetch(`/api/v3/microstructure/composite-signals/${selectedInstrument}`);
      if (response.ok) {
        const data = await response.json();
        setSignals(data.data);
        
        // Add to history
        if (data.data) {
          setSignalHistory(prev => [...prev.slice(-9), {
            timestamp: new Date().toISOString(),
            signal: data.data.microstructure_signal,
            accuracy: data.data.confidence
          }]);
        }
        
        // Fetch historical signals for better context
        await fetchHistoricalSignals();
      }
    } catch (err) {
      setError('Failed to fetch microstructure signals');
    }
  }, [selectedInstrument, fetchHistoricalSignals]);

  // Toggle analysis
  const toggleAnalysis = useCallback(async () => {
    try {
      if (isAnalysisActive) {
        await fetch(`/api/v3/microstructure/stop-analysis/${selectedInstrument}`, {
          method: 'POST'
        });
        setIsAnalysisActive(false);
      } else {
        await fetch(`/api/v3/microstructure/start-analysis/${selectedInstrument}`, {
          method: 'POST'
        });
        setIsAnalysisActive(true);
      }
    } catch (err) {
      setError('Failed to toggle analysis');
    }
  }, [selectedInstrument, isAnalysisActive]);

  // Auto-refresh when analysis is active
  useEffect(() => {
    let interval: NodeJS.Timeout;
    
    if (isAnalysisActive) {
      interval = setInterval(fetchSignals, 3000); // Every 3 seconds
    }
    
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isAnalysisActive, fetchSignals]);

  // Initial fetch
  useEffect(() => {
    fetchSignals();
  }, [fetchSignals]);

  // Helper functions
  const getSignalColor = (signal: number) => {
    if (signal > 0.3) return 'text-green-400';
    if (signal < -0.3) return 'text-red-400';
    return 'text-yellow-400';
  };

  const getSignalIcon = (signal: number) => {
    if (signal > 0.3) return <TrendingUp className="h-5 w-5 text-green-400" />;
    if (signal < -0.3) return <TrendingDown className="h-5 w-5 text-red-400" />;
    return <Activity className="h-5 w-5 text-yellow-400" />;
  };

  const getBiasColor = (bias: string) => {
    switch (bias) {
      case 'bullish': return 'bg-green-900 text-green-300 border-green-600';
      case 'bearish': return 'bg-red-900 text-red-300 border-red-600';
      default: return 'bg-yellow-900 text-yellow-300 border-yellow-600';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-white flex items-center space-x-2">
            <Zap className="h-6 w-6 text-blue-400" />
            <span>Microstructure Signals & Insights</span>
          </h2>
          
          <div className="flex items-center space-x-4">
            {/* Instrument Selector */}
            <select
              value={selectedInstrument}
              onChange={(e) => setSelectedInstrument(Number(e.target.value))}
              className="bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white text-sm"
            >
              {instruments.map((inst) => (
                <option key={inst.token} value={inst.token}>
                  {inst.name}
                </option>
              ))}
            </select>
            
            {/* Analysis Toggle */}
            <button
              onClick={toggleAnalysis}
              className={`px-4 py-2 rounded-lg font-medium text-sm transition-colors ${
                isAnalysisActive
                  ? 'bg-red-600 hover:bg-red-700 text-white'
                  : 'bg-green-600 hover:bg-green-700 text-white'
              }`}
            >
              {isAnalysisActive ? 'Stop Analysis' : 'Start Analysis'}
            </button>
            
            <div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-xs ${
              isAnalysisActive ? 'bg-green-900 text-green-300' : 'bg-gray-700 text-gray-400'
            }`}>
              <div className={`w-2 h-2 rounded-full ${
                isAnalysisActive ? 'bg-green-400 animate-pulse' : 'bg-gray-400'
              }`} />
              <span>{isAnalysisActive ? 'ANALYZING' : 'IDLE'}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-900 border border-red-600 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <AlertTriangle className="h-5 w-5 text-red-400" />
            <span className="text-red-200">{error}</span>
          </div>
        </div>
      )}

      {/* Main Signals Dashboard */}
      {signals && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Primary Signal */}
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center space-x-2">
              {getSignalIcon(signals.signal_strength)}
              <span>Primary Microstructure Signal</span>
            </h3>
            
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-gray-300">Signal Strength:</span>
                <span className={`text-2xl font-bold ${getSignalColor(signals.signal_strength)}`}>
                  {signals.signal_strength > 0 ? '+' : ''}{signals.signal_strength.toFixed(3)}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-gray-300">Market Bias:</span>
                <span className={`px-3 py-1 rounded-full text-sm font-semibold border ${getBiasColor(signals.bias)}`}>
                  {signals.bias.toUpperCase()}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-gray-300">Confidence:</span>
                <span className="text-lg font-semibold text-white">
                  {(signals.confidence * 100).toFixed(1)}%
                </span>
              </div>
              
              <div className="mt-4 p-3 bg-gray-700 rounded-lg">
                <p className="text-sm text-gray-300">{signals.interpretation}</p>
              </div>
            </div>
          </div>

          {/* Component Signals */}
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-lg font-semibold text-white mb-4">Component Analysis</h3>
            
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <BarChart3 className="h-4 w-4 text-blue-400" />
                  <span className="text-gray-300">Order Book Imbalance:</span>
                </div>
                <span className={`font-semibold ${getSignalColor(signals.obi_weighted)}`}>
                  {signals.obi_weighted.toFixed(3)}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Target className="h-4 w-4 text-green-400" />
                  <span className="text-gray-300">VWAP Momentum:</span>
                </div>
                <span className={`font-semibold ${getSignalColor(signals.vwap_momentum)}`}>
                  {signals.vwap_momentum.toFixed(3)}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Activity className="h-4 w-4 text-purple-400" />
                  <span className="text-gray-300">Trade Imbalance:</span>
                </div>
                <span className={`font-semibold ${getSignalColor(signals.trade_imbalance)}`}>
                  {signals.trade_imbalance.toFixed(3)}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Zap className="h-4 w-4 text-orange-400" />
                  <span className="text-gray-300">Liquidity Pressure:</span>
                </div>
                <span className={`font-semibold ${getSignalColor(signals.liquidity_pressure)}`}>
                  {signals.liquidity_pressure.toFixed(3)}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Signal History */}
      {signalHistory.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center space-x-2">
            <Clock className="h-5 w-5 text-blue-400" />
            <span>Signal History (Last 10)</span>
          </h3>
          
          <div className="space-y-2">
            {signalHistory.slice(-10).reverse().map((item, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-700 rounded-lg">
                <span className="text-gray-300 text-sm">
                  {new Date(item.timestamp).toLocaleTimeString()}
                </span>
                <div className="flex items-center space-x-4">
                  <span className={`font-semibold ${getSignalColor(item.signal)}`}>
                    {item.signal > 0 ? '+' : ''}{item.signal.toFixed(3)}
                  </span>
                  <span className="text-sm text-gray-400">
                    {(item.accuracy * 100).toFixed(1)}% confidence
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Alerts & Notifications */}
      {signals?.alerts && signals.alerts.length > 0 && (
        <div className="bg-yellow-900 border border-yellow-600 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-yellow-200 mb-3 flex items-center space-x-2">
            <AlertTriangle className="h-5 w-5" />
            <span>Market Alerts</span>
          </h3>
          
          <div className="space-y-2">
            {signals.alerts.map((alert, index) => (
              <div key={index} className="flex items-center space-x-2">
                <CheckCircle className="h-4 w-4 text-yellow-400" />
                <span className="text-yellow-200 text-sm">{alert}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Footer */}
      <div className="text-center text-gray-500 text-sm">
        <p>🧠 Analytical insights from market microstructure • For visual order flow, use Trading Dashboard → Order Flow DOM</p>
      </div>
    </div>
  );
};

export default MicrostructureSignals;
