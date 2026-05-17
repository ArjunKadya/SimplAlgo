import React from 'react';
import { Target, AlertTriangle, Brain } from 'lucide-react';

interface Signal {
  strategy: string;
  signal: string;
  confidence: number;
  target_price: number;
  stop_loss: number;
  timestamp: string;
}

interface TradingSignalsProps {
  signals: Signal[];
}

const TradingSignals: React.FC<TradingSignalsProps> = ({ signals }) => {
  const getSignalColor = (signal: string) => {
    switch (signal.toLowerCase()) {
      case 'buy':
      case 'long':
        return 'text-green-400 bg-green-900';
      case 'sell':
      case 'short':
        return 'text-red-400 bg-red-900';
      case 'hold':
        return 'text-yellow-400 bg-yellow-900';
      default:
        return 'text-gray-400 bg-gray-700';
    }
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-400';
    if (confidence >= 0.6) return 'text-yellow-400';
    return 'text-red-400';
  };

  return (
    <div className="bg-gray-800 rounded-lg p-6">
      <div className="flex items-center space-x-2 mb-4">
        <Brain className="w-5 h-5 text-blue-400" />
        <h2 className="text-xl font-semibold text-white">AI Trading Signals</h2>
      </div>

      <div className="space-y-3">
        {signals.length === 0 ? (
          <div className="text-center py-8 text-gray-400">
            <Target className="w-12 h-12 mx-auto mb-2 opacity-50" />
            <p>Waiting for signals...</p>
          </div>
        ) : (
          signals.slice(0, 5).map((signal, index) => (
            <div key={index} className="bg-gray-700 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-2">
                  <span className={`px-2 py-1 rounded text-xs font-semibold ${getSignalColor(signal.signal)}`}>
                    {signal.signal.toUpperCase()}
                  </span>
                  <span className="text-sm text-gray-300">{signal.strategy}</span>
                </div>
                <span className={`text-sm font-semibold ${getConfidenceColor(signal.confidence)}`}>
                  {(signal.confidence * 100).toFixed(0)}%
                </span>
              </div>

              <div className="grid grid-cols-2 gap-2 text-xs text-gray-400">
                <div className="flex items-center space-x-1">
                  <Target className="w-3 h-3" />
                  <span>Target: ₹{signal.target_price?.toFixed(2) || 'N/A'}</span>
                </div>
                <div className="flex items-center space-x-1">
                  <AlertTriangle className="w-3 h-3" />
                  <span>SL: ₹{signal.stop_loss?.toFixed(2) || 'N/A'}</span>
                </div>
              </div>

              <div className="text-xs text-gray-500 mt-2">
                {new Date(signal.timestamp).toLocaleTimeString()}
              </div>
            </div>
          ))
        )}
      </div>

      {signals.length > 5 && (
        <div className="mt-4 text-center">
          <button className="text-blue-400 hover:text-blue-300 text-sm">
            View All Signals ({signals.length})
          </button>
        </div>
      )}
    </div>
  );
};

export default TradingSignals;
