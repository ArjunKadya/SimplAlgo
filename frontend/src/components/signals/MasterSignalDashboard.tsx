/**
 * Master Signal Dashboard - Compact version for main trading dashboard
 * Quick decision-making component with minimal cognitive load
 */

import React, { useState, useEffect, useCallback } from 'react';
import { 
  Target, 
  TrendingUp, 
  TrendingDown, 
  Eye, 
  RefreshCw,
  ChevronRight
} from 'lucide-react';
import { masterSignalApi } from '../../services/api';

interface QuickSignal {
  action: 'BUY' | 'SELL' | 'WAIT';
  symbol: string;
  confidence: number;
  position_size: number;
  reasoning: string;
  strategies_agreed: number;
  total_strategies: number;
}

interface MasterSignalDashboardProps {
  symbols?: string[];
  onSignalClick?: (signal: QuickSignal) => void;
  compact?: boolean;
}

const MasterSignalDashboard: React.FC<MasterSignalDashboardProps> = ({
  symbols = ['NIFTY', 'BANKNIFTY'],
  onSignalClick,
  compact = false
}) => {
  const [signals, setSignals] = useState<QuickSignal[]>([]);
  const [loading, setLoading] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());

  const fetchQuickSignals = useCallback(async () => {
    setLoading(true);
    try {
      const data = await masterSignalApi.getQuickSignals(symbols);
      setSignals(data.signals || []);
      setLastUpdate(new Date());
    } catch (error) {
      console.error('Error fetching quick signals:', error);
    } finally {
      setLoading(false);
    }
  }, [symbols]);

  useEffect(() => {
    fetchQuickSignals();
    const interval = setInterval(fetchQuickSignals, 30000); // 30s refresh
    return () => clearInterval(interval);
  }, [symbols, fetchQuickSignals]);

  const getSignalColor = (action: string, confidence: number) => {
    if (action === 'WAIT') return 'border-yellow-500 bg-yellow-900/20';
    if (confidence < 0.5) return 'border-gray-500 bg-gray-900/20';
    return action === 'BUY' 
      ? 'border-green-500 bg-green-900/20' 
      : 'border-red-500 bg-red-900/20';
  };

  const getActionIcon = (action: string) => {
    switch (action) {
      case 'BUY': return <TrendingUp className="w-5 h-5 text-green-400" />;
      case 'SELL': return <TrendingDown className="w-5 h-5 text-red-400" />;
      default: return <Eye className="w-5 h-5 text-yellow-400" />;
    }
  };

  const formatCurrency = (amount: number) => {
    if (amount >= 100000) return `₹${(amount / 100000).toFixed(1)}L`;
    if (amount >= 1000) return `₹${(amount / 1000).toFixed(1)}K`;
    return `₹${amount.toFixed(0)}`;
  };

  if (compact) {
    const primarySignal = signals.find(s => s.action !== 'WAIT') || signals[0];
    
    if (!primarySignal) {
      return (
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-4">
          <div className="flex items-center justify-between">
            <span className="text-gray-400">No active signals</span>
            {loading && <RefreshCw className="w-4 h-4 animate-spin text-blue-400" />}
          </div>
        </div>
      );
    }

    return (
      <div 
        className={`border-2 rounded-lg p-4 cursor-pointer transition-all hover:scale-105 ${getSignalColor(primarySignal.action, primarySignal.confidence)}`}
        onClick={() => onSignalClick?.(primarySignal)}
      >
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center space-x-2">
            {getActionIcon(primarySignal.action)}
            <span className="font-bold text-white">{primarySignal.action}</span>
            <span className="text-sm text-gray-400">{primarySignal.symbol}</span>
          </div>
          <ChevronRight className="w-4 h-4 text-gray-400" />
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-lg font-bold text-white">
            {(primarySignal.confidence * 100).toFixed(0)}%
          </span>
          <span className="text-sm text-gray-400">
            {formatCurrency(primarySignal.position_size)}
          </span>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-3">
          <Target className="w-6 h-6 text-blue-400" />
          <h3 className="text-lg font-semibold text-white">Quick Signals</h3>
        </div>
        
        <div className="flex items-center space-x-2">
          <span className="text-xs text-gray-400">
            {lastUpdate.toLocaleTimeString()}
          </span>
          <button 
            onClick={fetchQuickSignals}
            disabled={loading}
            className="text-blue-400 hover:text-blue-300 disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      <div className="space-y-3">
        {signals.length === 0 ? (
          <div className="text-center py-6 text-gray-400">
            <Target className="w-8 h-8 mx-auto mb-2 opacity-50" />
            <p>Analyzing signals...</p>
          </div>
        ) : (
          signals.map((signal, index) => (
            <div 
              key={index}
              className={`border-2 rounded-lg p-4 cursor-pointer transition-all hover:bg-gray-800/50 ${getSignalColor(signal.action, signal.confidence)}`}
              onClick={() => onSignalClick?.(signal)}
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-3">
                  {getActionIcon(signal.action)}
                  <div>
                    <span className="font-bold text-white text-lg">{signal.action}</span>
                    <span className="ml-2 text-gray-400">{signal.symbol}</span>
                  </div>
                </div>
                
                <div className="text-right">
                  <div className="text-lg font-bold text-white">
                    {(signal.confidence * 100).toFixed(0)}%
                  </div>
                  <div className="text-xs text-gray-400">confidence</div>
                </div>
              </div>

              <div className="flex items-center justify-between">
                <div className="text-sm text-gray-300">
                  {signal.reasoning.substring(0, 50)}...
                </div>
                
                <div className="text-right">
                  <div className="text-blue-400 font-semibold">
                    {formatCurrency(signal.position_size)}
                  </div>
                  <div className="text-xs text-gray-400">
                    {signal.strategies_agreed}/{signal.total_strategies} agree
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {signals.length > 0 && (
        <div className="mt-4 text-center">
          <button 
            onClick={() => onSignalClick?.(signals[0])}
            className="text-blue-400 hover:text-blue-300 text-sm underline"
          >
            View detailed analysis →
          </button>
        </div>
      )}
    </div>
  );
};

export default MasterSignalDashboard;
