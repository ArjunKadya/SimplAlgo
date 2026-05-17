/**
 * Enhanced Master Signal Dashboard
 * Comprehensive signal analysis with historical data integration
 */

import React, { useState, useEffect, useCallback } from 'react';
import { 
  Target, 
  TrendingUp, 
  TrendingDown, 
  Eye, 
  RefreshCw,
  ChevronRight,
  History,
  BarChart3,
  Activity,
  Zap,
  AlertTriangle
} from 'lucide-react';
import { 
  masterSignalApi, 
  signalsApi, 
  analyticsApi,
  getSignalColor, 
  getTrafficLightColor, 
  formatSignalStrength,
  calculateSignalScore,
  getSignalStatusColor,
  formatHoldingPeriod,
  getPerformanceGrade
} from '../../services/api';

// ================================
// TYPE DEFINITIONS
// ================================

interface EnhancedSignal {
  action: 'BUY' | 'SELL' | 'WAIT';
  symbol: string;
  confidence: number;
  position_size: number;
  reasoning: string;
  strategies_agreed: number;
  total_strategies: number;
  traffic_light: 'GREEN' | 'YELLOW' | 'RED';
  target_price?: number;
  stop_loss?: number;
  risk_reward_ratio?: number;
  timeframe?: string;
  strength?: string;
}

interface SignalHistory {
  recent_signals: any[];
  performance_summary: {
    total_signals: number;
    success_rate: number;
    avg_confidence: number;
    total_pnl: number;
  };
}

interface EnhancedMasterSignalDashboardProps {
  symbols?: string[];
  onSignalClick?: (signal: EnhancedSignal) => void;
  showHistory?: boolean;
  showAnalytics?: boolean;
  compact?: boolean;
}

// ================================
// MAIN COMPONENT
// ================================

const EnhancedMasterSignalDashboard: React.FC<EnhancedMasterSignalDashboardProps> = ({
  symbols = ['NIFTY', 'BANKNIFTY'],
  onSignalClick,
  showHistory = true,
  showAnalytics = true,
  compact = false
}) => {
  const [signals, setSignals] = useState<EnhancedSignal[]>([]);
  const [history, setHistory] = useState<SignalHistory | null>(null);
  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());
  const [activeTab, setActiveTab] = useState<'current' | 'history' | 'analytics'>('current');

  // ================================
  // DATA FETCHING
  // ================================

  const fetchCurrentSignals = useCallback(async () => {
    setLoading(true);
    try {
      const data = await masterSignalApi.getQuickSignals(symbols);
      setSignals(data.signals || []);
      setLastUpdate(new Date());
    } catch (error) {
      console.error('Error fetching current signals:', error);
    } finally {
      setLoading(false);
    }
  }, [symbols]);

  const fetchSignalHistory = useCallback(async () => {
    if (!showHistory) return;
    
    setHistoryLoading(true);
    try {
      const [historyData, summaryData] = await Promise.all([
        signalsApi.getSignalHistory(undefined, 'master_signal_generator', undefined, undefined, 1, 10),
        signalsApi.getSignalSummary()
      ]);

      setHistory({
        recent_signals: historyData.signals,
        performance_summary: {
          total_signals: summaryData.total_signals,
          success_rate: summaryData.success_rate || 0,
          avg_confidence: summaryData.avg_confidence,
          total_pnl: summaryData.total_pnl || 0
        }
      });
    } catch (error) {
      console.error('Error fetching signal history:', error);
    } finally {
      setHistoryLoading(false);
    }
  }, [showHistory]);

  // ================================
  // EFFECTS
  // ================================

  useEffect(() => {
    fetchCurrentSignals();
    fetchSignalHistory();
    
    const interval = setInterval(() => {
      fetchCurrentSignals();
    }, 30000); // 30s refresh for current signals
    
    const historyInterval = setInterval(() => {
      fetchSignalHistory();
    }, 300000); // 5min refresh for history
    
    return () => {
      clearInterval(interval);
      clearInterval(historyInterval);
    };
  }, [fetchCurrentSignals, fetchSignalHistory]);

  // ================================
  // UTILITY FUNCTIONS
  // ================================

  const getSignalBorderColor = (signal: EnhancedSignal) => {
    if (signal.action === 'WAIT') return 'border-yellow-500 bg-yellow-900/20';
    if (signal.confidence < 0.5) return 'border-gray-500 bg-gray-900/20';
    return signal.action === 'BUY' 
      ? 'border-green-500 bg-green-900/20' 
      : 'border-red-500 bg-red-900/20';
  };

  const getActionIcon = (action: string) => {
    switch (action) {
      case 'BUY': return <TrendingUp className="w-4 h-4 text-green-500" />;
      case 'SELL': return <TrendingDown className="w-4 h-4 text-red-500" />;
      default: return <Eye className="w-4 h-4 text-yellow-500" />;
    }
  };

  const formatTimeAgo = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const minutes = Math.floor(diff / 60000);
    
    if (minutes < 1) return 'Just now';
    if (minutes < 60) return `${minutes}m ago`;
    if (minutes < 1440) return `${Math.floor(minutes / 60)}h ago`;
    return `${Math.floor(minutes / 1440)}d ago`;
  };

  // ================================
  // RENDER FUNCTIONS
  // ================================

  const renderCurrentSignals = () => (
    <div className="space-y-3">
      {loading ? (
        <div className="flex items-center justify-center py-8">
          <RefreshCw className="w-6 h-6 animate-spin text-blue-500" />
          <span className="ml-2 text-gray-400">Loading signals...</span>
        </div>
      ) : signals.length === 0 ? (
        <div className="text-center py-8 text-gray-400">
          <Target className="w-8 h-8 mx-auto mb-2 opacity-50" />
          <p>No active signals available</p>
        </div>
      ) : (
        signals.map((signal, index) => (
          <div 
            key={`${signal.symbol}-${index}`}
            className={`p-4 rounded-lg border-2 transition-all duration-200 hover:shadow-lg cursor-pointer ${getSignalBorderColor(signal)}`}
            onClick={() => onSignalClick?.(signal)}
          >
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-3">
                {getActionIcon(signal.action)}
                <span className="font-bold text-lg">{signal.symbol}</span>
                <div className={`w-3 h-3 rounded-full ${getTrafficLightColor(signal.traffic_light)}`} />
              </div>
              <div className="text-right">
                <div className="text-sm text-gray-400">Confidence</div>
                <div className="font-bold">{(signal.confidence * 100).toFixed(0)}%</div>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4 mb-3">
              <div>
                <div className="text-sm text-gray-400">Action</div>
                <div className={`font-semibold ${getSignalColor(signal.action, signal.confidence)}`}>
                  {signal.action}
                </div>
              </div>
              <div>
                <div className="text-sm text-gray-400">Size</div>
                <div className="font-semibold">₹{signal.position_size.toLocaleString()}</div>
              </div>
            </div>

            {signal.target_price && signal.stop_loss && (
              <div className="grid grid-cols-2 gap-4 mb-3">
                <div>
                  <div className="text-sm text-gray-400">Target</div>
                  <div className="font-semibold text-green-400">₹{signal.target_price}</div>
                </div>
                <div>
                  <div className="text-sm text-gray-400">Stop Loss</div>
                  <div className="font-semibold text-red-400">₹{signal.stop_loss}</div>
                </div>
              </div>
            )}

            <div className="mb-3">
              <div className="text-sm text-gray-400 mb-1">Strategy Agreement</div>
              <div className="flex items-center space-x-2">
                <div className="flex-1 bg-gray-700 rounded-full h-2">
                  <div 
                    className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                    style={{ width: `${(signal.strategies_agreed / signal.total_strategies) * 100}%` }}
                  />
                </div>
                <span className="text-sm font-medium">
                  {signal.strategies_agreed}/{signal.total_strategies}
                </span>
              </div>
            </div>

            {!compact && (
              <div className="text-sm text-gray-300 bg-gray-800/50 p-2 rounded">
                {signal.reasoning}
              </div>
            )}

            <div className="flex justify-between items-center mt-3">
              <div className="text-xs text-gray-500">
                Signal Score: {calculateSignalScore(signal.confidence, signal.strategies_agreed / signal.total_strategies)}
              </div>
              <ChevronRight className="w-4 h-4 text-gray-400" />
            </div>
          </div>
        ))
      )}
    </div>
  );

  const renderHistory = () => {
    if (!showHistory || !history) return null;

    return (
      <div className="space-y-4">
        {/* Performance Summary */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-gray-800/50 p-3 rounded-lg">
            <div className="text-sm text-gray-400">Total Signals</div>
            <div className="text-xl font-bold">{history.performance_summary.total_signals}</div>
          </div>
          <div className="bg-gray-800/50 p-3 rounded-lg">
            <div className="text-sm text-gray-400">Success Rate</div>
            <div className="text-xl font-bold text-green-400">
              {(history.performance_summary.success_rate * 100).toFixed(1)}%
            </div>
          </div>
          <div className="bg-gray-800/50 p-3 rounded-lg">
            <div className="text-sm text-gray-400">Avg Confidence</div>
            <div className="text-xl font-bold">
              {(history.performance_summary.avg_confidence * 100).toFixed(0)}%
            </div>
          </div>
          <div className="bg-gray-800/50 p-3 rounded-lg">
            <div className="text-sm text-gray-400">Total P&L</div>
            <div className={`text-xl font-bold ${history.performance_summary.total_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              ₹{history.performance_summary.total_pnl.toLocaleString()}
            </div>
          </div>
        </div>

        {/* Recent Signals */}
        <div className="space-y-2">
          <h4 className="font-semibold text-gray-300">Recent Signals</h4>
          {historyLoading ? (
            <div className="flex items-center justify-center py-4">
              <RefreshCw className="w-5 h-5 animate-spin text-blue-500" />
              <span className="ml-2 text-gray-400">Loading history...</span>
            </div>
          ) : (
            history.recent_signals.map((signal, index) => (
              <div key={signal.id || index} className="bg-gray-800/30 p-3 rounded border border-gray-700">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    {getActionIcon(signal.action)}
                    <span className="font-medium">{signal.symbol}</span>
                    <span className={`px-2 py-1 rounded text-xs ${getSignalStatusColor(signal.status)} bg-opacity-20`}>
                      {signal.status}
                    </span>
                  </div>
                  <div className="text-right">
                    <div className="text-sm">{(signal.confidence * 100).toFixed(0)}%</div>
                    <div className="text-xs text-gray-500">
                      {formatTimeAgo(signal.created_at)}
                    </div>
                  </div>
                </div>
                {signal.performance && (
                  <div className="mt-2 flex items-center space-x-4 text-sm">
                    <span className={`${signal.performance.pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                      P&L: ₹{signal.performance.pnl?.toFixed(2) || 0}
                    </span>
                    {signal.performance.holding_period && (
                      <span className="text-gray-400">
                        Duration: {formatHoldingPeriod(signal.performance.holding_period)}
                      </span>
                    )}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    );
  };

  // ================================
  // MAIN RENDER
  // ================================

  if (compact) {
    return (
      <div className="bg-gray-900 border border-gray-700 rounded-lg p-4">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-white flex items-center">
            <Target className="w-5 h-5 mr-2 text-blue-500" />
            Master Signals
          </h3>
          <button
            onClick={fetchCurrentSignals}
            className="p-2 hover:bg-gray-800 rounded transition-colors"
            disabled={loading}
          >
            <RefreshCw className={`w-4 h-4 text-gray-400 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
        {renderCurrentSignals()}
      </div>
    );
  }

  return (
    <div className="bg-gray-900 border border-gray-700 rounded-lg">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-700">
        <h3 className="text-xl font-semibold text-white flex items-center">
          <Target className="w-6 h-6 mr-2 text-blue-500" />
          Master Signal Dashboard
        </h3>
        <div className="flex items-center space-x-2">
          <span className="text-sm text-gray-400">
            Last updated: {lastUpdate.toLocaleTimeString()}
          </span>
          <button
            onClick={fetchCurrentSignals}
            className="p-2 hover:bg-gray-800 rounded transition-colors"
            disabled={loading}
          >
            <RefreshCw className={`w-5 h-5 text-gray-400 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-gray-700">
        <button
          onClick={() => setActiveTab('current')}
          className={`px-4 py-3 font-medium transition-colors ${
            activeTab === 'current' 
              ? 'text-blue-500 border-b-2 border-blue-500' 
              : 'text-gray-400 hover:text-gray-300'
          }`}
        >
          <Activity className="w-4 h-4 inline mr-2" />
          Current Signals
        </button>
        {showHistory && (
          <button
            onClick={() => setActiveTab('history')}
            className={`px-4 py-3 font-medium transition-colors ${
              activeTab === 'history' 
                ? 'text-blue-500 border-b-2 border-blue-500' 
                : 'text-gray-400 hover:text-gray-300'
            }`}
          >
            <History className="w-4 h-4 inline mr-2" />
            History & Performance
          </button>
        )}
        {showAnalytics && (
          <button
            onClick={() => setActiveTab('analytics')}
            className={`px-4 py-3 font-medium transition-colors ${
              activeTab === 'analytics' 
                ? 'text-blue-500 border-b-2 border-blue-500' 
                : 'text-gray-400 hover:text-gray-300'
            }`}
          >
            <BarChart3 className="w-4 h-4 inline mr-2" />
            Analytics
          </button>
        )}
      </div>

      {/* Content */}
      <div className="p-4">
        {activeTab === 'current' && renderCurrentSignals()}
        {activeTab === 'history' && renderHistory()}
        {activeTab === 'analytics' && (
          <div className="text-center py-8 text-gray-400">
            <BarChart3 className="w-8 h-8 mx-auto mb-2 opacity-50" />
            <p>Advanced analytics coming soon...</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default EnhancedMasterSignalDashboard;
