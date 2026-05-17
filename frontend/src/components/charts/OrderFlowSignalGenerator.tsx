/**
 * Order Flow Signal Generator
 * Based on Trader Dale's order flow principles and professional trading patterns
 * Analyzes footprint data to generate actionable trading signals
 */

import React, { useEffect, useState, useCallback, useMemo } from 'react';
import { TrendingUp, TrendingDown, Target, Eye, Activity } from 'lucide-react';

// Signal storage service
const storeOrderFlowSignal = async (signal: OrderFlowSignal, instrumentToken: number, symbol: string) => {
  try {
    const response = await fetch('/api/v3/signals/order-flow', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        instrument_token: instrumentToken,
        symbol: symbol,
        signal_type: signal.type,
        pattern: signal.pattern,
        description: signal.description,
        strength: signal.strength,
        price: signal.price,
        confidence: signal.confidence,
        target_price: signal.targetPrice,
        stop_loss: signal.stopLoss,
        volume: signal.volume,
        context: signal.context,
        expires_at: new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString() // Expire in 24 hours
      })
    });

    if (!response.ok) {
      throw new Error('Failed to store signal');
    }

    const result = await response.json();
    console.log('Signal stored successfully:', result.signal_id);
    return true;
  } catch (error) {
    console.error('Error storing order flow signal:', error);
    return false;
  }
};

// Helper function to get instrument token from symbol
const getInstrumentTokenFromSymbol = (symbol: string): number => {
  const symbolMap: Record<string, number> = {
    'NIFTY': 256265,
    'BANKNIFTY': 260105,
    'FINNIFTY': 264969
  };
  return symbolMap[symbol] || 256265; // Default to NIFTY
};

interface OrderFlowLevel {
  price: number;
  bidVolume: number;
  askVolume: number;
  totalVolume: number;
  imbalance: number;
  cumulativeDelta: number;
  buyVolume?: number;
  sellVolume?: number;
}

interface OrderFlowSignal {
  id: string;
  type: 'BUY' | 'SELL' | 'NEUTRAL';
  pattern: string;
  description: string;
  strength: 'WEAK' | 'MODERATE' | 'STRONG';
  price: number;
  timestamp: number;
  confidence: number; // 0-100
  targetPrice?: number;
  stopLoss?: number;
  context: string;
  volume: number;
}

interface OrderFlowSignalGeneratorProps {
  orderFlowData: any;
  priceLevels: OrderFlowLevel[];
  historicalData: any[];
  symbol: string;
  formatPrice: (price: number) => string;
  formatVolume: (volume: number) => string;
}

export const OrderFlowSignalGenerator: React.FC<OrderFlowSignalGeneratorProps> = ({
  orderFlowData,
  priceLevels,
  historicalData,
  symbol,
  formatPrice,
  formatVolume
}) => {
  const [signals, setSignals] = useState<OrderFlowSignal[]>([]);
  const [lastUpdate, setLastUpdate] = useState<number>(Date.now());

  // Extract derived data from props
  const volumeProfile = useMemo(() => orderFlowData?.volumeProfile || [], [orderFlowData?.volumeProfile]);
  const currentPrice = orderFlowData?.ltp || 0;

  // Key order flow pattern detection functions
  
  // 1. High Volume Node (HVN) Detection
  const detectHighVolumeNodes = useCallback((): OrderFlowSignal[] => {
    if (!volumeProfile.length) return [];

    const avgVolume = volumeProfile.reduce((sum: number, vp: any) => sum + vp.volume, 0) / volumeProfile.length;
    const hvnThreshold = avgVolume * 2.5; // 2.5x average volume
    
    const hvnLevels = volumeProfile.filter((vp: any) => vp.volume > hvnThreshold);
    const signals: OrderFlowSignal[] = [];

    hvnLevels.forEach((hvn: any) => {
      const distanceFromPrice = Math.abs(hvn.price - currentPrice);
      const tickDistance = distanceFromPrice / 0.05; // NIFTY tick size
      
      if (tickDistance <= 10) { // Within 10 ticks
        const buyDominance = hvn.buyVolume / (hvn.buyVolume + hvn.sellVolume);
        
        if (buyDominance > 0.65) {
          signals.push({
            id: `hvn_buy_${hvn.price}`,
            type: 'BUY',
            pattern: 'High Volume Node Support',
            description: `Strong buying interest at ${hvn.price.toFixed(2)} with ${hvn.volume} volume`,
            strength: 'STRONG',
            price: hvn.price,
            timestamp: Date.now(),
            confidence: Math.min(90, 60 + (buyDominance - 0.65) * 100),
            targetPrice: hvn.price + (0.05 * 5), // 5 ticks up
            stopLoss: hvn.price - (0.05 * 3), // 3 ticks down
            context: `HVN with ${(buyDominance * 100).toFixed(1)}% buy dominance`,
            volume: hvn.volume
          });
        } else if (buyDominance < 0.35) {
          signals.push({
            id: `hvn_sell_${hvn.price}`,
            type: 'SELL',
            pattern: 'High Volume Node Resistance',
            description: `Strong selling pressure at ${hvn.price.toFixed(2)} with ${hvn.volume} volume`,
            strength: 'STRONG',
            price: hvn.price,
            timestamp: Date.now(),
            confidence: Math.min(90, 60 + (0.35 - buyDominance) * 100),
            targetPrice: hvn.price - (0.05 * 5), // 5 ticks down
            stopLoss: hvn.price + (0.05 * 3), // 3 ticks up
            context: `HVN with ${((1 - buyDominance) * 100).toFixed(1)}% sell dominance`,
            volume: hvn.volume
          });
        }
      }
    });

    return signals;
  }, [volumeProfile, currentPrice]);

  // 2. Delta Divergence Detection
  const detectDeltaDivergence = useCallback((): OrderFlowSignal[] => {
    if (!priceLevels.length || priceLevels.length < 10) return [];

    const recentLevels = priceLevels.slice(-10);
    const priceDirection = recentLevels[recentLevels.length - 1].price - recentLevels[0].price;
    const deltaDirection = recentLevels[recentLevels.length - 1].cumulativeDelta - recentLevels[0].cumulativeDelta;
    
    const signals: OrderFlowSignal[] = [];

    // Bullish divergence: Price down, Delta up
    if (priceDirection < 0 && deltaDirection > Math.abs(priceDirection) * 100) {
      signals.push({
        id: `delta_bull_div_${Date.now()}`,
        type: 'BUY',
        pattern: 'Bullish Delta Divergence',
        description: 'Price declining but buying pressure increasing (hidden strength)',
        strength: 'MODERATE',
        price: currentPrice,
        timestamp: Date.now(),
        confidence: 75,
        targetPrice: currentPrice + (Math.abs(priceDirection) * 0.5),
        stopLoss: currentPrice - (Math.abs(priceDirection) * 0.3),
        context: `Price: ${priceDirection.toFixed(2)}, Delta: +${deltaDirection}`,
        volume: recentLevels.reduce((sum, l) => sum + l.totalVolume, 0)
      });
    }

    // Bearish divergence: Price up, Delta down
    if (priceDirection > 0 && deltaDirection < -Math.abs(priceDirection) * 100) {
      signals.push({
        id: `delta_bear_div_${Date.now()}`,
        type: 'SELL',
        pattern: 'Bearish Delta Divergence',
        description: 'Price rising but selling pressure increasing (hidden weakness)',
        strength: 'MODERATE',
        price: currentPrice,
        timestamp: Date.now(),
        confidence: 75,
        targetPrice: currentPrice - (Math.abs(priceDirection) * 0.5),
        stopLoss: currentPrice + (Math.abs(priceDirection) * 0.3),
        context: `Price: +${priceDirection.toFixed(2)}, Delta: ${deltaDirection}`,
        volume: recentLevels.reduce((sum, l) => sum + l.totalVolume, 0)
      });
    }

    return signals;
  }, [priceLevels, currentPrice]);

  // 3. Order Flow Imbalance Detection
  const detectOrderFlowImbalance = useCallback((): OrderFlowSignal[] => {
    if (!priceLevels.length) return [];

    const signals: OrderFlowSignal[] = [];
    const recentLevels = priceLevels.slice(-5); // Last 5 levels

    // Look for clusters of imbalanced levels
    const buyImbalanceLevels = recentLevels.filter(level => {
      const buyVol = level.buyVolume || level.bidVolume || 0;
      const sellVol = level.sellVolume || level.askVolume || 0;
      const total = buyVol + sellVol;
      return total > 0 && (buyVol / total) > 0.7; // 70%+ buy dominance
    });

    const sellImbalanceLevels = recentLevels.filter(level => {
      const buyVol = level.buyVolume || level.bidVolume || 0;
      const sellVol = level.sellVolume || level.askVolume || 0;
      const total = buyVol + sellVol;
      return total > 0 && (sellVol / total) > 0.7; // 70%+ sell dominance
    });

    // Strong buy imbalance cluster
    if (buyImbalanceLevels.length >= 3) {
      const avgPrice = buyImbalanceLevels.reduce((sum, l) => sum + l.price, 0) / buyImbalanceLevels.length;
      const totalVolume = buyImbalanceLevels.reduce((sum, l) => sum + l.totalVolume, 0);
      
      signals.push({
        id: `buy_imbalance_${Date.now()}`,
        type: 'BUY',
        pattern: 'Buy Order Flow Cluster',
        description: `${buyImbalanceLevels.length} consecutive levels with strong buy imbalance`,
        strength: 'STRONG',
        price: avgPrice,
        timestamp: Date.now(),
        confidence: Math.min(95, 70 + (buyImbalanceLevels.length * 5)),
        targetPrice: avgPrice + (0.05 * 8), // 8 ticks up
        stopLoss: avgPrice - (0.05 * 4), // 4 ticks down
        context: `${buyImbalanceLevels.length} levels with 70%+ buy dominance`,
        volume: totalVolume
      });
    }

    // Strong sell imbalance cluster
    if (sellImbalanceLevels.length >= 3) {
      const avgPrice = sellImbalanceLevels.reduce((sum, l) => sum + l.price, 0) / sellImbalanceLevels.length;
      const totalVolume = sellImbalanceLevels.reduce((sum, l) => sum + l.totalVolume, 0);
      
      signals.push({
        id: `sell_imbalance_${Date.now()}`,
        type: 'SELL',
        pattern: 'Sell Order Flow Cluster',
        description: `${sellImbalanceLevels.length} consecutive levels with strong sell imbalance`,
        strength: 'STRONG',
        price: avgPrice,
        timestamp: Date.now(),
        confidence: Math.min(95, 70 + (sellImbalanceLevels.length * 5)),
        targetPrice: avgPrice - (0.05 * 8), // 8 ticks down
        stopLoss: avgPrice + (0.05 * 4), // 4 ticks up
        context: `${sellImbalanceLevels.length} levels with 70%+ sell dominance`,
        volume: totalVolume
      });
    }

    return signals;
  }, [priceLevels]);

  // 4. Point of Control (POC) Signal Detection
  const detectPOCSignals = useCallback((): OrderFlowSignal[] => {
    const poc = volumeProfile.find((vp: any) => vp.isPOC);
    if (!poc) return [];

    const signals: OrderFlowSignal[] = [];
    const distanceFromPOC = Math.abs(currentPrice - poc.price);
    const tickDistance = distanceFromPOC / 0.05;

    // Price approaching POC
    if (tickDistance <= 5 && tickDistance > 2) {
      const buyDominance = poc.buyVolume / (poc.buyVolume + poc.sellVolume);
      
      if (buyDominance > 0.6) {
        signals.push({
          id: `poc_support_${poc.price}`,
          type: 'BUY',
          pattern: 'POC Support Zone',
          description: `Price approaching Point of Control at ${poc.price.toFixed(2)} (max volume level)`,
          strength: 'MODERATE',
          price: poc.price,
          timestamp: Date.now(),
          confidence: 80,
          targetPrice: poc.price + (0.05 * 6),
          stopLoss: poc.price - (0.05 * 3),
          context: `POC with ${poc.volume} volume, ${(buyDominance * 100).toFixed(1)}% buy`,
          volume: poc.volume
        });
      } else if (buyDominance < 0.4) {
        signals.push({
          id: `poc_resistance_${poc.price}`,
          type: 'SELL',
          pattern: 'POC Resistance Zone',
          description: `Price approaching Point of Control at ${poc.price.toFixed(2)} (max volume level)`,
          strength: 'MODERATE',
          price: poc.price,
          timestamp: Date.now(),
          confidence: 80,
          targetPrice: poc.price - (0.05 * 6),
          stopLoss: poc.price + (0.05 * 3),
          context: `POC with ${poc.volume} volume, ${((1-buyDominance) * 100).toFixed(1)}% sell`,
          volume: poc.volume
        });
      }
    }

    return signals;
  }, [volumeProfile, currentPrice]);

  // 5. Volume Gap Detection (Unfinished Business)
  const detectVolumeGaps = useCallback((): OrderFlowSignal[] => {
    if (!volumeProfile.length) return [];

    const signals: OrderFlowSignal[] = [];
    const avgVolume = volumeProfile.reduce((sum: number, vp: any) => sum + vp.volume, 0) / volumeProfile.length;
    const lowVolumeThreshold = avgVolume * 0.3; // 30% of average volume

    // Find low volume nodes (gaps)
    const volumeGaps = volumeProfile.filter((vp: any) => vp.volume < lowVolumeThreshold);
    
    volumeGaps.forEach((gap: any) => {
      const distanceFromPrice = Math.abs(gap.price - currentPrice);
      const tickDistance = distanceFromPrice / 0.05;
      
      // If price is approaching a volume gap
      if (tickDistance <= 8 && tickDistance > 3) {
        signals.push({
          id: `volume_gap_${gap.price}`,
          type: 'NEUTRAL',
          pattern: 'Volume Gap (Unfinished Business)',
          description: `Low volume area at ${gap.price.toFixed(2)} - potential fill zone`,
          strength: 'WEAK',
          price: gap.price,
          timestamp: Date.now(),
          confidence: 60,
          context: `Gap with only ${gap.volume} volume (${(gap.volume/avgVolume*100).toFixed(0)}% of average)`,
          volume: gap.volume
        });
      }
    });

    return signals;
  }, [volumeProfile, currentPrice]);

  // Generate all signals
  const generateSignals = useCallback(() => {
    const allSignals: OrderFlowSignal[] = [
      ...detectHighVolumeNodes(),
      ...detectDeltaDivergence(),
      ...detectOrderFlowImbalance(),
      ...detectPOCSignals(),
      ...detectVolumeGaps()
    ];

    // Sort by confidence and timestamp
    allSignals.sort((a, b) => {
      if (a.confidence !== b.confidence) return b.confidence - a.confidence;
      return b.timestamp - a.timestamp;
    });

    // Keep only top 10 most relevant signals
    const topSignals = allSignals.slice(0, 10);
    setSignals(topSignals);
    setLastUpdate(Date.now());
    
    // Store signals in database for persistence
    const instrumentToken = getInstrumentTokenFromSymbol(symbol);
    topSignals.forEach(async (signal) => {
      await storeOrderFlowSignal(signal, instrumentToken, symbol);
    });
  }, [detectHighVolumeNodes, detectDeltaDivergence, detectOrderFlowImbalance, detectPOCSignals, detectVolumeGaps, symbol]);

  // Update signals when data changes
  useEffect(() => {
    if (orderFlowData && priceLevels.length > 0) {
      generateSignals();
    }
  }, [orderFlowData, priceLevels, currentPrice, generateSignals]);

  const getSignalIcon = (signal: OrderFlowSignal) => {
    switch (signal.type) {
      case 'BUY': return <TrendingUp className="h-4 w-4 text-green-400" />;
      case 'SELL': return <TrendingDown className="h-4 w-4 text-red-400" />;
      default: return <Eye className="h-4 w-4 text-yellow-400" />;
    }
  };

  const getSignalColor = (signal: OrderFlowSignal) => {
    switch (signal.type) {
      case 'BUY': return 'border-green-500 bg-green-900 bg-opacity-20';
      case 'SELL': return 'border-red-500 bg-red-900 bg-opacity-20';
      default: return 'border-yellow-500 bg-yellow-900 bg-opacity-20';
    }
  };

  const getStrengthColor = (strength: string) => {
    switch (strength) {
      case 'STRONG': return 'text-green-400';
      case 'MODERATE': return 'text-yellow-400';
      default: return 'text-gray-400';
    }
  };

  return (
    <div className="bg-gray-900 border border-gray-700 rounded-lg p-4 h-full overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <Activity className="h-5 w-5 text-blue-400" />
          <h3 className="text-white font-bold">Order Flow Signals</h3>
          <span className="text-xs text-gray-400 bg-gray-800 px-2 py-1 rounded">
            {symbol}
          </span>
        </div>
        <div className="text-xs text-gray-400">
          Updated: {new Date(lastUpdate).toLocaleTimeString()}
        </div>
      </div>

      {/* Signals List */}
      <div className="space-y-3 overflow-y-auto" style={{ height: 'calc(100% - 60px)' }}>
        {signals.length === 0 ? (
          <div className="text-center text-gray-400 py-8">
            <Target className="h-8 w-8 mx-auto mb-2 opacity-50" />
            <p>No order flow signals detected</p>
            <p className="text-xs mt-1">Analyzing market microstructure...</p>
          </div>
        ) : (
          signals.map((signal) => (
            <div
              key={signal.id}
              className={`border rounded-lg p-3 ${getSignalColor(signal)} hover:bg-opacity-30 transition-all cursor-pointer`}
            >
              {/* Signal Header */}
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-2">
                  {getSignalIcon(signal)}
                  <span className="font-semibold text-white text-sm">
                    {signal.pattern}
                  </span>
                  <span className={`text-xs px-2 py-1 rounded ${getStrengthColor(signal.strength)} bg-gray-800`}>
                    {signal.strength}
                  </span>
                </div>
                <div className="text-xs text-gray-400">
                  {signal.confidence}% confidence
                </div>
              </div>

              {/* Signal Details */}
              <div className="text-sm text-gray-300 mb-2">
                {signal.description}
              </div>

              {/* Price Levels */}
              <div className="grid grid-cols-3 gap-2 text-xs">
                <div>
                  <span className="text-gray-400">Entry: </span>
                  <span className="text-yellow-300 font-mono">
                    {signal.price.toFixed(2)}
                  </span>
                </div>
                {signal.targetPrice && (
                  <div>
                    <span className="text-gray-400">Target: </span>
                    <span className="text-green-300 font-mono">
                      {signal.targetPrice.toFixed(2)}
                    </span>
                  </div>
                )}
                {signal.stopLoss && (
                  <div>
                    <span className="text-gray-400">Stop: </span>
                    <span className="text-red-300 font-mono">
                      {signal.stopLoss.toFixed(2)}
                    </span>
                  </div>
                )}
              </div>

              {/* Context */}
              <div className="text-xs text-gray-500 mt-2 border-t border-gray-700 pt-2">
                {signal.context}
              </div>

              {/* Timestamp */}
              <div className="text-xs text-gray-600 mt-1">
                {new Date(signal.timestamp).toLocaleTimeString()}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default OrderFlowSignalGenerator;
