import React, { useState, useEffect, useMemo, useCallback } from 'react';
import { 
  TrendingUp, 
  TrendingDown, 
  Activity, 
  BarChart3, 
  Target, 
  Zap, 
  AlertTriangle,
  Info,
  Gauge,
  ArrowUpDown,
  Timer,
  DollarSign
} from 'lucide-react';
import AdvancedOrderFlow from './AdvancedOrderFlow';

// Types for microstructure data
interface OBIData {
  instrument_token: number;
  timestamp: string;
  obi_levels: {
    L1: number;
    L2: number;
    L3: number;
    L4: number;
    L5: number;
  };
  obi_weighted: number;
  obi_momentum: number;
  obi_trend: number;
  obi_volatility: number;
  interpretation: string;
}

interface VWAPData {
  instrument_token: number;
  timestamp: string;
  vwap: number;
  vwap_deviation: number;
  time_weighted_vwap: number;
  vwap_trend: number;
  interpretation: string;
}

interface TradeImbalanceData {
  instrument_token: number;
  timestamp: string;
  trade_imbalance: number;
  buy_pressure: number;
  sell_pressure: number;
  count_imbalance: number;
  buy_volume: number;
  sell_volume: number;
  aggressive_ratio: number;
  interpretation: string;
}

interface MarketImpactData {
  instrument_token: number;
  timestamp: string;
  impact_estimates: {
    [key: string]: {
      buy_impact_bps: number;
      sell_impact_bps: number;
      avg_impact_bps: number;
    };
  };
  impact_level: 'low' | 'medium' | 'high';
  interpretation: string;
}

interface CompositeSignals {
  instrument_token: number;
  timestamp: string;
  liquidity_pressure: number;
  vwap_momentum: number;
  microstructure_signal: number;
  microstructure_bias: 'bullish' | 'bearish' | 'neutral';
  high_impact_warning: boolean;
  impact_level: string;
  signal_strength: number;
  confidence: number;
  interpretation: string;
}

interface MicrostructureSummary {
  instrument_token: number;
  periods_analyzed: number;
  averages: {
    obi_weighted: number;
    trade_imbalance: number;
    vwap_deviation: number;
    buy_pressure: number;
  };
  trend_analysis: {
    consistency_score: number;
    trend_strength: number;
  };
  latest_signal: number;
  latest_bias: string;
}

const MarketMicrostructure: React.FC = () => {
  // State for different microstructure data
  const [selectedInstrument, setSelectedInstrument] = useState<number>(256265); // NIFTY
  const [activeTab, setActiveTab] = useState<'overview' | 'orderflow' | 'obi' | 'vwap' | 'trade-flow' | 'impact'>('overview');
  const [isAnalysisActive, setIsAnalysisActive] = useState<boolean>(false);
  
  // Data states
  const [obiData, setObiData] = useState<OBIData | null>(null);
  const [vwapData, setVwapData] = useState<VWAPData | null>(null);
  const [tradeImbalanceData, setTradeImbalanceData] = useState<TradeImbalanceData | null>(null);
  const [marketImpactData, setMarketImpactData] = useState<MarketImpactData | null>(null);
  const [compositeSignals, setCompositeSignals] = useState<CompositeSignals | null>(null);
  const [summary, setSummary] = useState<MicrostructureSummary | null>(null);
  
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Available instruments
  const instruments = [
    { token: 256265, symbol: 'NIFTY', name: 'NIFTY 50' },
    { token: 260105, symbol: 'BANKNIFTY', name: 'BANK NIFTY' },
    { token: 264969, symbol: 'FINNIFTY', name: 'NIFTY FINANCIAL' },
  ];

  // API calls
  const fetchMicrostructureData = useCallback(async (instrumentToken: number) => {
    setLoading(true);
    setError(null);
    
    try {
      const [obiRes, vwapRes, tradeRes, impactRes, signalsRes, summaryRes] = await Promise.allSettled([
        fetch(`/api/v3/microstructure/obi/${instrumentToken}`),
        fetch(`/api/v3/microstructure/vwap/${instrumentToken}`),
        fetch(`/api/v3/microstructure/trade-imbalance/${instrumentToken}`),
        fetch(`/api/v3/microstructure/market-impact/${instrumentToken}`),
        fetch(`/api/v3/microstructure/composite-signals/${instrumentToken}`),
        fetch(`/api/v3/microstructure/summary/${instrumentToken}`)
      ]);

      // Process successful responses
      if (obiRes.status === 'fulfilled' && obiRes.value.ok) {
        const data = await obiRes.value.json();
        setObiData(data.data);
      }
      
      if (vwapRes.status === 'fulfilled' && vwapRes.value.ok) {
        const data = await vwapRes.value.json();
        setVwapData(data.data);
      }
      
      if (tradeRes.status === 'fulfilled' && tradeRes.value.ok) {
        const data = await tradeRes.value.json();
        setTradeImbalanceData(data.data);
      }
      
      if (impactRes.status === 'fulfilled' && impactRes.value.ok) {
        const data = await impactRes.value.json();
        setMarketImpactData(data.data);
      }
      
      if (signalsRes.status === 'fulfilled' && signalsRes.value.ok) {
        const data = await signalsRes.value.json();
        setCompositeSignals(data.data);
      }
      
      if (summaryRes.status === 'fulfilled' && summaryRes.value.ok) {
        const data = await summaryRes.value.json();
        setSummary(data.data);
      }
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch microstructure data');
    } finally {
      setLoading(false);
    }
  }, []);

  // Start/Stop analysis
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

  // Auto-refresh data when analysis is active
  useEffect(() => {
    let interval: NodeJS.Timeout;
    
    if (isAnalysisActive) {
      interval = setInterval(() => {
        fetchMicrostructureData(selectedInstrument);
      }, 2000); // Refresh every 2 seconds
    }
    
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isAnalysisActive, selectedInstrument, fetchMicrostructureData]);

  // Initial data fetch
  useEffect(() => {
    fetchMicrostructureData(selectedInstrument);
  }, [selectedInstrument, fetchMicrostructureData]);

  // Helper function to get signal color
  const getSignalColor = (value: number, type: 'signal' | 'pressure' | 'deviation' = 'signal') => {
    if (type === 'signal') {
      if (value > 0.3) return 'text-green-400';
      if (value < -0.3) return 'text-red-400';
      return 'text-yellow-400';
    }
    
    if (type === 'pressure') {
      if (value > 0.6) return 'text-green-400';
      if (value < 0.4) return 'text-red-400';
      return 'text-blue-400';
    }
    
    if (type === 'deviation') {
      if (Math.abs(value) > 1) return 'text-red-400';
      if (Math.abs(value) > 0.5) return 'text-yellow-400';
      return 'text-green-400';
    }
    
    return 'text-gray-400';
  };

  // Helper function to get progress bar color
  const getProgressColor = (value: number, centered: boolean = false) => {
    if (centered) {
      return value > 0 ? 'bg-green-500' : 'bg-red-500';
    }
    
    if (value > 0.6) return 'bg-green-500';
    if (value > 0.3) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  // Render signal strength indicator
  const SignalStrengthIndicator: React.FC<{ strength: number; label: string }> = ({ strength, label }) => (
    <div className="flex items-center space-x-2">
      <span className="text-sm text-gray-400 w-16">{label}:</span>
      <div className="flex-1 bg-gray-700 rounded-full h-2">
        <div 
          className={`h-2 rounded-full transition-all duration-300 ${getProgressColor(strength)}`}
          style={{ width: `${Math.abs(strength) * 100}%` }}
        />
      </div>
      <span className={`text-sm font-mono w-12 ${getSignalColor(strength)}`}>
        {(strength > 0 ? '+' : '') + strength.toFixed(2)}
      </span>
    </div>
  );

  // Render metric card
  const MetricCard: React.FC<{ 
    title: string; 
    value: number; 
    format?: 'percent' | 'decimal' | 'bps'; 
    interpretation?: string;
    icon: React.ReactNode;
  }> = ({ title, value, format = 'decimal', interpretation, icon }) => {
    const formatValue = (val: number) => {
      switch (format) {
        case 'percent': return `${(val * 100).toFixed(2)}%`;
        case 'bps': return `${val.toFixed(1)} bps`;
        default: return val.toFixed(3);
      }
    };

    return (
      <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center space-x-2">
            {icon}
            <h3 className="text-sm font-medium text-gray-300">{title}</h3>
          </div>
          <span className={`text-lg font-mono font-bold ${getSignalColor(value)}`}>
            {formatValue(value)}
          </span>
        </div>
        {interpretation && (
          <p className="text-xs text-gray-400 mt-2">{interpretation}</p>
        )}
      </div>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-white flex items-center space-x-2">
            <Activity className="h-6 w-6 text-blue-400" />
            <span>Market Microstructure Analysis</span>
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
          </div>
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

      {/* Error Display */}
      {error && (
        <div className="bg-red-900 border border-red-600 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <AlertTriangle className="h-5 w-5 text-red-400" />
            <span className="text-red-200">{error}</span>
          </div>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="flex items-center justify-center p-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-400"></div>
        </div>
      )}

      {/* Content based on active tab */}
      {!loading && (
        <div className="space-y-6">
          {/* Overview Tab */}
          {activeTab === 'overview' && compositeSignals && (
            <div className="space-y-6">
              {/* Composite Signals */}
              <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center space-x-2">
                  <Zap className="h-5 w-5 text-yellow-400" />
                  <span>Composite Microstructure Signals</span>
                </h3>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                  <MetricCard
                    title="Microstructure Signal"
                    value={compositeSignals.microstructure_signal}
                    icon={<Activity className="h-4 w-4 text-blue-400" />}
                    interpretation={compositeSignals.interpretation}
                  />
                  
                  <MetricCard
                    title="Signal Confidence"
                    value={compositeSignals.confidence}
                    format="percent"
                    icon={<Target className="h-4 w-4 text-green-400" />}
                  />
                </div>

                <div className="space-y-3">
                  <SignalStrengthIndicator 
                    strength={compositeSignals.liquidity_pressure} 
                    label="Liquidity" 
                  />
                  <SignalStrengthIndicator 
                    strength={compositeSignals.vwap_momentum} 
                    label="VWAP Mom" 
                  />
                  <SignalStrengthIndicator 
                    strength={compositeSignals.signal_strength} 
                    label="Strength" 
                  />
                </div>

                {/* Bias and Warnings */}
                <div className="mt-4 flex items-center justify-between">
                  <div className={`px-3 py-1 rounded-full text-sm font-medium ${
                    compositeSignals.microstructure_bias === 'bullish' ? 'bg-green-900 text-green-200' :
                    compositeSignals.microstructure_bias === 'bearish' ? 'bg-red-900 text-red-200' :
                    'bg-gray-700 text-gray-300'
                  }`}>
                    {compositeSignals.microstructure_bias.toUpperCase()} BIAS
                  </div>
                  
                  {compositeSignals.high_impact_warning && (
                    <div className="flex items-center space-x-1 text-red-400 text-sm">
                      <AlertTriangle className="h-4 w-4" />
                      <span>High Impact Warning</span>
                    </div>
                  )}
                </div>
              </div>

              {/* Summary Statistics */}
              {summary && (
                <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
                  <h3 className="text-lg font-semibold text-white mb-4">Analysis Summary</h3>
                  
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <MetricCard
                      title="Avg OBI"
                      value={summary.averages.obi_weighted}
                      icon={<BarChart3 className="h-4 w-4" />}
                    />
                    <MetricCard
                      title="Avg Trade Imbalance"
                      value={summary.averages.trade_imbalance}
                      icon={<ArrowUpDown className="h-4 w-4" />}
                    />
                    <MetricCard
                      title="VWAP Deviation"
                      value={summary.averages.vwap_deviation}
                      format="percent"
                      icon={<Target className="h-4 w-4" />}
                    />
                    <MetricCard
                      title="Buy Pressure"
                      value={summary.averages.buy_pressure}
                      format="percent"
                      icon={<TrendingUp className="h-4 w-4" />}
                    />
                  </div>
                  
                  <div className="mt-4 text-sm text-gray-400">
                    Analysis based on {summary.periods_analyzed} periods
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Advanced Order Flow Tab */}
          {activeTab === 'orderflow' && (
            <AdvancedOrderFlow 
              instrumentToken={selectedInstrument}
              symbol={instruments.find(i => i.token === selectedInstrument)?.symbol || 'NIFTY'}
              maxLevels={20}
              enableVolumeProfile={true}
              enableTimeAndSales={true}
            />
          )}

          {/* Order Book Imbalance Tab */}
          {activeTab === 'obi' && obiData && (
            <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
              <h3 className="text-lg font-semibold text-white mb-4">Order Book Imbalance Analysis</h3>
              
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-6">
                {Object.entries(obiData.obi_levels).map(([level, value]) => (
                  <MetricCard
                    key={level}
                    title={`OBI ${level}`}
                    value={value}
                    icon={<BarChart3 className="h-4 w-4" />}
                  />
                ))}
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <MetricCard
                  title="Weighted OBI"
                  value={obiData.obi_weighted}
                  icon={<Activity className="h-4 w-4 text-blue-400" />}
                  interpretation={obiData.interpretation}
                />
                <MetricCard
                  title="OBI Momentum"
                  value={obiData.obi_momentum}
                  icon={<TrendingUp className="h-4 w-4" />}
                />
                <MetricCard
                  title="OBI Volatility"
                  value={obiData.obi_volatility}
                  icon={<Activity className="h-4 w-4" />}
                />
              </div>
            </div>
          )}

          {/* VWAP Tab */}
          {activeTab === 'vwap' && vwapData && (
            <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
              <h3 className="text-lg font-semibold text-white mb-4">VWAP Analysis</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <MetricCard
                  title="Current VWAP"
                  value={vwapData.vwap}
                  icon={<Target className="h-4 w-4 text-green-400" />}
                />
                <MetricCard
                  title="VWAP Deviation"
                  value={vwapData.vwap_deviation}
                  format="percent"
                  icon={<ArrowUpDown className="h-4 w-4" />}
                  interpretation={vwapData.interpretation}
                />
                <MetricCard
                  title="Time Weighted VWAP"
                  value={vwapData.time_weighted_vwap}
                  icon={<Timer className="h-4 w-4" />}
                />
                <MetricCard
                  title="VWAP Trend"
                  value={vwapData.vwap_trend}
                  format="percent"
                  icon={<TrendingUp className="h-4 w-4" />}
                />
              </div>
            </div>
          )}

          {/* Trade Flow Tab */}
          {activeTab === 'trade-flow' && tradeImbalanceData && (
            <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
              <h3 className="text-lg font-semibold text-white mb-4">Trade Flow Analysis</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                <MetricCard
                  title="Trade Imbalance"
                  value={tradeImbalanceData.trade_imbalance}
                  icon={<ArrowUpDown className="h-4 w-4" />}
                  interpretation={tradeImbalanceData.interpretation}
                />
                <MetricCard
                  title="Buy Pressure"
                  value={tradeImbalanceData.buy_pressure}
                  format="percent"
                  icon={<TrendingUp className="h-4 w-4 text-green-400" />}
                />
                <MetricCard
                  title="Sell Pressure"
                  value={tradeImbalanceData.sell_pressure}
                  format="percent"
                  icon={<TrendingDown className="h-4 w-4 text-red-400" />}
                />
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <MetricCard
                  title="Buy Volume"
                  value={tradeImbalanceData.buy_volume}
                  icon={<Activity className="h-4 w-4" />}
                />
                <MetricCard
                  title="Sell Volume"
                  value={tradeImbalanceData.sell_volume}
                  icon={<Activity className="h-4 w-4" />}
                />
                <MetricCard
                  title="Aggressive Ratio"
                  value={tradeImbalanceData.aggressive_ratio}
                  format="percent"
                  icon={<Zap className="h-4 w-4" />}
                />
              </div>
            </div>
          )}

          {/* Market Impact Tab */}
          {activeTab === 'impact' && marketImpactData && (
            <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
              <h3 className="text-lg font-semibold text-white mb-4">Market Impact Estimates</h3>
              
              <div className="space-y-4">
                {Object.entries(marketImpactData.impact_estimates).map(([size, impact]) => (
                  <div key={size} className="bg-gray-700 rounded-lg p-4">
                    <h4 className="text-md font-medium text-white mb-3">{size.replace('_', ' ').toUpperCase()}</h4>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <MetricCard
                        title="Buy Impact"
                        value={impact.buy_impact_bps}
                        format="bps"
                        icon={<TrendingUp className="h-4 w-4 text-green-400" />}
                      />
                      <MetricCard
                        title="Sell Impact"
                        value={impact.sell_impact_bps}
                        format="bps"
                        icon={<TrendingDown className="h-4 w-4 text-red-400" />}
                      />
                      <MetricCard
                        title="Average Impact"
                        value={impact.avg_impact_bps}
                        format="bps"
                        icon={<DollarSign className="h-4 w-4" />}
                      />
                    </div>
                  </div>
                ))}
              </div>
              
              <div className="mt-4 p-4 bg-gray-700 rounded-lg">
                <div className="flex items-center space-x-2 mb-2">
                  <Info className="h-4 w-4 text-blue-400" />
                  <span className="text-sm font-medium text-gray-300">Impact Level: </span>
                  <span className={`text-sm font-bold ${
                    marketImpactData.impact_level === 'low' ? 'text-green-400' :
                    marketImpactData.impact_level === 'medium' ? 'text-yellow-400' :
                    'text-red-400'
                  }`}>
                    {marketImpactData.impact_level.toUpperCase()}
                  </span>
                </div>
                <p className="text-sm text-gray-400">{marketImpactData.interpretation}</p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default MarketMicrostructure;
