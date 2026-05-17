/**
 * Enhanced Professional Order Flow V2 - Tab-based Architecture
 * Separate components for DOM, Footprint, and Hybrid views
 */

import React, { useEffect, useRef, useState, useCallback } from 'react';
import { Settings, Maximize2, Minimize2, Activity, TrendingUp, TrendingDown, BarChart3, Target } from 'lucide-react';
import { FootprintChart } from './FootprintChart';
import { smartDataService } from '../../services/smartDataService';
import OrderFlowSignalGenerator from './OrderFlowSignalGenerator';

interface OrderFlowLevel {
  price: number;
  bidVolume: number;
  askVolume: number;
  bidOrders: number;
  askOrders: number;
  totalVolume: number;
  imbalance: number;
  cumulativeDelta: number;
  buyVolume?: number;
  sellVolume?: number;
  trades?: number;
  vwap?: number;
  // Professional footprint data
  buyFootprint?: number;
  sellFootprint?: number;
  footprintImbalance?: number;
  pocLevel?: boolean; // Point of Control
  valueAreaHigh?: boolean;
  valueAreaLow?: boolean;
}

interface TimeAndSale {
  time: string;
  price: number;
  volume: number;
  side: 'buy' | 'sell' | 'neutral';
  aggressive: boolean;
}

interface VolumeProfile {
  price: number;
  volume: number;
  buyVolume: number;
  sellVolume: number;
  trades: number;
  vwap: number;
  isPOC?: boolean;
  valueArea?: 'high' | 'low' | 'inside' | 'outside';
}

interface OrderFlowData {
  ltp: number;
  levels: OrderFlowLevel[];
  timeAndSales: TimeAndSale[];
  volumeProfile: VolumeProfile[];
  netDelta: number;
  cumulativeDelta: number;
  totalBuyVolume: number;
  totalSellVolume: number;
  avgTradeSize: number;
  marketImbalance: number;
  lastUpdate: string;
}

interface ProfessionalOrderFlowProps {
  instrumentToken: number;
  symbol: string;
  height?: number | string;
  showVolumeProfile?: boolean;
  showTimeAndSales?: boolean;
  maxLevels?: number;
  theme?: 'dark' | 'light';
}

// DOM Component - Traditional Depth of Market
const DOMView: React.FC<{
  orderFlowData: OrderFlowData;
  priceLevels: OrderFlowLevel[];
  formatPrice: (price: number) => string;
  formatVolume: (volume: number) => string;
  getDOMVolumeColor: (volume: number, side: 'bid' | 'ask', intensity: number) => string;
  getVolumeIntensity: (volume: number, maxVolume: number) => number;
  maxVolume: number;
}> = ({ orderFlowData, priceLevels, formatPrice, formatVolume, getDOMVolumeColor, getVolumeIntensity, maxVolume }) => {
  
  return (
    <div className="flex-1 overflow-hidden">
      {/* DOM Headers */}
      <div className="bg-gray-800 border-b border-gray-700 grid grid-cols-8 text-xs font-bold text-gray-200">
        <div className="p-2 text-center border-r border-gray-700 bg-green-900 bg-opacity-40">BID SIZE</div>
        <div className="p-2 text-center border-r border-gray-700 bg-green-900 bg-opacity-20">BID ORDERS</div>
        <div className="p-2 text-center border-r border-gray-700 bg-yellow-900 bg-opacity-40 text-yellow-300">PRICE</div>
        <div className="p-2 text-center border-r border-gray-700 bg-red-900 bg-opacity-20">ASK ORDERS</div>
        <div className="p-2 text-center border-r border-gray-700 bg-red-900 bg-opacity-40">ASK SIZE</div>
        <div className="p-2 text-center border-r border-gray-700 bg-blue-900 bg-opacity-30">DELTA</div>
        <div className="p-2 text-center border-r border-gray-700 bg-purple-900 bg-opacity-30">CUM Δ</div>
        <div className="p-2 text-center bg-orange-900 bg-opacity-30">IMBALANCE</div>
      </div>

      {/* DOM Price Levels */}
      <div className="overflow-y-auto flex-1" style={{ height: 'calc(100% - 40px)' }}>
        {priceLevels.map((level, index) => {
          const isLTP = Math.abs(level.price - orderFlowData.ltp) < 0.025;
          const bidIntensity = getVolumeIntensity(level.bidVolume, maxVolume);
          const askIntensity = getVolumeIntensity(level.askVolume, maxVolume);
          
          return (
            <div 
              key={index}
              className={`grid grid-cols-8 border-b border-gray-800 h-7 text-xs hover:bg-gray-800 transition-colors ${
                isLTP ? 'bg-yellow-900 bg-opacity-30 border-yellow-600 border-2' : ''
              }`}
            >
              {/* Bid Volume */}
              <div 
                className="p-1 text-right border-r border-gray-700 flex items-center justify-end font-mono"
                style={{ 
                  backgroundColor: level.bidVolume > 0 ? getDOMVolumeColor(level.bidVolume, 'bid', bidIntensity) : 'transparent'
                }}
              >
                {level.bidVolume > 0 && (
                  <span className="text-green-300 font-bold">
                    {formatVolume(level.bidVolume)}
                  </span>
                )}
              </div>
              
              {/* Bid Orders */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center text-green-400 font-mono">
                {level.bidOrders > 0 && (
                  <span className="text-xs">{level.bidOrders}</span>
                )}
              </div>
              
              {/* Price */}
              <div className={`p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono font-bold ${
                isLTP ? 'text-yellow-300 bg-yellow-900 bg-opacity-50' : 'text-white bg-gray-800'
              }`}>
                {formatPrice(level.price)}
              </div>
              
              {/* Ask Orders */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center text-red-400 font-mono">
                {level.askOrders > 0 && (
                  <span className="text-xs">{level.askOrders}</span>
                )}
              </div>
              
              {/* Ask Volume */}
              <div 
                className="p-1 text-left border-r border-gray-700 flex items-center justify-start font-mono"
                style={{ 
                  backgroundColor: level.askVolume > 0 ? getDOMVolumeColor(level.askVolume, 'ask', askIntensity) : 'transparent'
                }}
              >
                {level.askVolume > 0 && (
                  <span className="text-red-300 font-bold">
                    {formatVolume(level.askVolume)}
                  </span>
                )}
              </div>
              
              {/* Delta */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono text-xs">
                <span className={level.imbalance >= 0 ? 'text-green-400' : 'text-red-400'}>
                  {level.imbalance !== 0 ? (level.imbalance >= 0 ? '+' : '') + formatVolume(level.imbalance) : ''}
                </span>
              </div>
              
              {/* Cumulative Delta */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono text-xs">
                <span className={level.cumulativeDelta >= 0 ? 'text-green-400' : 'text-red-400'}>
                  {level.cumulativeDelta !== 0 ? formatVolume(level.cumulativeDelta) : ''}
                </span>
              </div>
              
              {/* Imbalance % */}
              <div className="p-1 text-center flex items-center justify-center font-mono text-xs">
                {level.totalVolume > 0 && (
                  <span className={level.imbalance >= 0 ? 'text-green-400' : 'text-red-400'}>
                    {((level.imbalance / level.totalVolume) * 100).toFixed(0)}%
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// Enhanced Footprint Component - Sierra Chart Style with Professional Chart
const FootprintView: React.FC<{
  orderFlowData: OrderFlowData;
  priceLevels: OrderFlowLevel[];
  formatPrice: (price: number) => string;
  formatVolume: (volume: number) => string;
  getDOMVolumeColor: (volume: number, side: 'bid' | 'ask', intensity: number) => string;
  getVolumeIntensity: (volume: number, maxVolume: number) => number;
  maxVolume: number;
  symbol: string;
}> = ({ orderFlowData, priceLevels, formatPrice, formatVolume, getDOMVolumeColor, getVolumeIntensity, maxVolume, symbol }) => {
  
  if (!orderFlowData) {
    return (
      <div className="flex-1 flex items-center justify-center text-gray-400">
        <div className="text-center">
          <BarChart3 className="w-12 h-12 mx-auto mb-4 opacity-50" />
          <p>Loading Professional Footprint Chart...</p>
        </div>
      </div>
    );
  }
  
  return (
    <div className="flex-1 overflow-hidden">
      {/* Footprint Table Headers */}
      <div className="bg-gray-800 border-b border-gray-700 grid grid-cols-5 text-xs font-bold text-gray-200">
        <div className="p-2 text-center border-r border-gray-700 bg-green-900 bg-opacity-40">BUY VOL</div>
        <div className="p-2 text-center border-r border-gray-700 bg-blue-900 bg-opacity-40">BID x ASK</div>
        <div className="p-2 text-center border-r border-gray-700 bg-yellow-900 bg-opacity-40 text-yellow-300">PRICE</div>
        <div className="p-2 text-center border-r border-gray-700 bg-blue-900 bg-opacity-40">BID x ASK</div>
        <div className="p-2 text-center bg-red-900 bg-opacity-40">SELL VOL</div>
      </div>

      {/* Footprint Table Data */}
      <div className="overflow-y-auto" style={{ height: 'calc(100% - 40px)' }}>
        {priceLevels.map((level, index) => {
          const isLTP = Math.abs(level.price - orderFlowData.ltp) < 0.025;
          const buyVol = level.buyVolume || 0;
          const askVol = level.askVolume || 0;
          const totalVol = buyVol + askVol;
          const buyRatio = totalVol > 0 ? (buyVol / totalVol) * 100 : 50;
          const sellRatio = totalVol > 0 ? (askVol / totalVol) * 100 : 50;
          
          return (
            <div 
              key={index}
              className={`grid grid-cols-5 border-b border-gray-800 h-8 text-xs hover:bg-gray-800 transition-colors ${
                isLTP ? 'bg-yellow-900 bg-opacity-30 border-yellow-600 border-2' : ''
              }`}
            >
              {/* Buy Volume */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center">
                {buyVol > 0 && (
                  <span 
                    className="text-green-300 font-bold font-mono px-2 py-1 rounded"
                    style={{ 
                      backgroundColor: `rgba(34, 197, 94, ${Math.min(buyRatio / 100, 0.6)})` 
                    }}
                  >
                    {formatVolume(buyVol)}
                  </span>
                )}
              </div>
              
              {/* Bid Orders x Ask Orders */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono text-blue-300">
                {level.bidOrders > 0 && level.askOrders > 0 && (
                  <span>{level.bidOrders} x {level.askOrders}</span>
                )}
              </div>
              
              {/* Price */}
              <div className={`p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono font-bold ${
                isLTP ? 'text-yellow-300 bg-yellow-900 bg-opacity-50' : 'text-white bg-gray-800'
              }`}>
                {formatPrice(level.price)}
              </div>
              
              {/* Bid Volume x Ask Volume */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono text-blue-300">
                {(buyVol > 0 || askVol > 0) && (
                  <span>{formatVolume(buyVol)} x {formatVolume(askVol)}</span>
                )}
              </div>
              
              {/* Sell Volume */}
              <div className="p-1 text-center flex items-center justify-center">
                {askVol > 0 && (
                  <span 
                    className="text-red-300 font-bold font-mono px-2 py-1 rounded"
                    style={{ 
                      backgroundColor: `rgba(239, 68, 68, ${Math.min(sellRatio / 100, 0.6)})` 
                    }}
                  >
                    {formatVolume(askVol)}
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// Hybrid Component - Combined View
const HybridView: React.FC<{
  orderFlowData: OrderFlowData;
  priceLevels: OrderFlowLevel[];
  formatPrice: (price: number) => string;
  formatVolume: (volume: number) => string;
  getDOMVolumeColor: (volume: number, side: 'bid' | 'ask', intensity: number) => string;
  getVolumeIntensity: (volume: number, maxVolume: number) => number;
  getFootprintColor: (buyVol: number, sellVol: number, maxVolume: number) => string;
  maxVolume: number;
}> = ({ orderFlowData, priceLevels, formatPrice, formatVolume, getDOMVolumeColor, getVolumeIntensity, getFootprintColor, maxVolume }) => {
  
  return (
    <div className="flex-1 overflow-hidden">
      {/* Hybrid Headers */}
      <div className="bg-gray-800 border-b border-gray-700 grid grid-cols-8 text-xs font-bold text-gray-200">
        <div className="p-2 text-center border-r border-gray-700 bg-green-900 bg-opacity-40">BID SIZE</div>
        <div className="p-2 text-center border-r border-gray-700 bg-green-900 bg-opacity-20">BID #</div>
        <div className="p-2 text-center border-r border-gray-700 bg-yellow-900 bg-opacity-40 text-yellow-300">PRICE</div>
        <div className="p-2 text-center border-r border-gray-700 bg-blue-900 bg-opacity-50">FOOTPRINT</div>
        <div className="p-2 text-center border-r border-gray-700 bg-red-900 bg-opacity-40">ASK SIZE</div>
        <div className="p-2 text-center border-r border-gray-700 bg-blue-900 bg-opacity-30">DELTA</div>
        <div className="p-2 text-center border-r border-gray-700 bg-purple-900 bg-opacity-30">CUM Δ</div>
        <div className="p-2 text-center bg-orange-900 bg-opacity-30">IMBAL%</div>
      </div>

      {/* Hybrid Price Levels */}
      <div className="overflow-y-auto" style={{ height: 'calc(100% - 40px)' }}>
        {priceLevels.map((level, index) => {
          const isLTP = Math.abs(level.price - orderFlowData.ltp) < 0.025;
          const bidIntensity = getVolumeIntensity(level.bidVolume, maxVolume);
          const askIntensity = getVolumeIntensity(level.askVolume, maxVolume);
          const footprintColor = getFootprintColor(level.buyFootprint || 0, level.sellFootprint || 0, maxVolume);
          
          return (
            <div 
              key={index}
              className={`grid grid-cols-8 border-b border-gray-800 h-7 text-xs hover:bg-gray-800 transition-colors ${
                isLTP ? 'bg-yellow-900 bg-opacity-30 border-yellow-600 border-2' : ''
              }`}
            >
              {/* Bid Volume */}
              <div 
                className="p-1 text-right border-r border-gray-700 flex items-center justify-end font-mono"
                style={{ 
                  backgroundColor: level.bidVolume > 0 ? getDOMVolumeColor(level.bidVolume, 'bid', bidIntensity) : 'transparent'
                }}
              >
                {level.bidVolume > 0 && (
                  <span className="text-green-300 font-bold">
                    {formatVolume(level.bidVolume)}
                  </span>
                )}
              </div>
              
              {/* Bid Orders */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center text-green-400 font-mono">
                {level.bidOrders > 0 && (
                  <span className="text-xs">{level.bidOrders}</span>
                )}
              </div>
              
              {/* Price */}
              <div className={`p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono font-bold ${
                isLTP ? 'text-yellow-300 bg-yellow-900 bg-opacity-50' : 'text-white bg-gray-800'
              }`}>
                {formatPrice(level.price)}
              </div>
              
              {/* Footprint */}
              <div 
                className="p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono relative"
                style={{ backgroundColor: footprintColor }}
              >
                {(level.buyFootprint || 0) + (level.sellFootprint || 0) > 0 && (
                  <div className="flex flex-col text-xs leading-tight relative z-10">
                    <span className="text-green-300 font-semibold">
                      {formatVolume(level.buyFootprint || 0)}
                    </span>
                    <span className="text-red-300 font-semibold">
                      {formatVolume(level.sellFootprint || 0)}
                    </span>
                  </div>
                )}
              </div>
              
              {/* Ask Volume */}
              <div 
                className="p-1 text-left border-r border-gray-700 flex items-center justify-start font-mono"
                style={{ 
                  backgroundColor: level.askVolume > 0 ? getDOMVolumeColor(level.askVolume, 'ask', askIntensity) : 'transparent'
                }}
              >
                {level.askVolume > 0 && (
                  <span className="text-red-300 font-bold">
                    {formatVolume(level.askVolume)}
                  </span>
                )}
              </div>
              
              {/* Delta */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono text-xs">
                <span className={level.imbalance >= 0 ? 'text-green-400' : 'text-red-400'}>
                  {level.imbalance !== 0 ? (level.imbalance >= 0 ? '+' : '') + formatVolume(level.imbalance) : ''}
                </span>
              </div>
              
              {/* Cumulative Delta */}
              <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono text-xs">
                <span className={level.cumulativeDelta >= 0 ? 'text-green-400' : 'text-red-400'}>
                  {level.cumulativeDelta !== 0 ? formatVolume(level.cumulativeDelta) : ''}
                </span>
              </div>
              
              {/* Imbalance % */}
              <div className="p-1 text-center flex items-center justify-center font-mono text-xs">
                {level.totalVolume > 0 && (
                  <span className={level.imbalance >= 0 ? 'text-green-400' : 'text-red-400'}>
                    {((level.imbalance / level.totalVolume) * 100).toFixed(0)}%
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// Data conversion function for FootprintChart
const convertToFootprintData = (orderFlowData: OrderFlowData, priceLevels: OrderFlowLevel[]) => {
  if (!orderFlowData) return [];
  
  // Create sample historical data with footprint information
  const currentTime = Date.now();
  const timeInterval = 60000; // 1 minute intervals
  const numBars = 50; // Last 50 bars
  
  return Array.from({ length: numBars }, (_, i) => {
    const barTime = currentTime - (numBars - 1 - i) * timeInterval;
    const basePrice = orderFlowData.ltp;
    const volatility = basePrice * 0.001; // 0.1% volatility
    
    // Generate OHLC data
    const open = basePrice + (Math.random() - 0.5) * volatility * 2;
    const close = basePrice + (Math.random() - 0.5) * volatility * 2;
    const high = Math.max(open, close) + Math.random() * volatility;
    const low = Math.min(open, close) - Math.random() * volatility;
    
    // Create price volumes for this bar using current order flow levels
    const priceVolumes = priceLevels.slice(0, 10).map(level => {
      const buyVolume = level.buyFootprint || level.bidVolume || Math.floor(Math.random() * 1000);
      const sellVolume = level.sellFootprint || level.askVolume || Math.floor(Math.random() * 1000);
      const totalVolume = buyVolume + sellVolume;
      const imbalance = totalVolume > 0 ? (buyVolume - sellVolume) / totalVolume : 0;
      
      return {
        price: level.price,
        buyVolume,
        sellVolume,
        totalVolume,
        imbalance
      };
    });
    
    return {
      time: barTime,
      open,
      high,
      low,
      close,
      volume: priceVolumes.reduce((sum, pv) => sum + pv.totalVolume, 0),
      priceVolumes
    };
  });
};

export const ProfessionalOrderFlow: React.FC<ProfessionalOrderFlowProps> = ({
  instrumentToken,
  symbol,
  height = 600,
  showVolumeProfile = true,
  showTimeAndSales = true,
  maxLevels = 20,
  theme = 'dark'
}) => {
  const [orderFlowData, setOrderFlowData] = useState<OrderFlowData | null>(null);
  const [historicalData, setHistoricalData] = useState<any[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [centerPrice, setCenterPrice] = useState<number | null>(null);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [activeTab, setActiveTab] = useState<'dom' | 'footprint' | 'chart' | 'hybrid' | 'signals'>('hybrid');
  const [dataSource, setDataSource] = useState<'live' | 'historical' | 'simulated'>('simulated');
  
  const wsRef = useRef<WebSocket | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // Professional formatting functions
  const formatVolume = useCallback((volume: number): string => {
    if (volume === 0) return '';
    if (volume >= 1000000) return (volume / 1000000).toFixed(1) + 'M';
    if (volume >= 1000) return (volume / 1000).toFixed(1) + 'K';
    return volume.toString();
  }, []);

  const formatPrice = useCallback((price: number): string => price.toFixed(2), []);

  // Fetch historical data as fallback when live data is not available
  const fetchHistoricalData = useCallback(async () => {
    try {
      console.log('🔄 Fetching historical data as fallback for order flow...');
      
      // First try microstructure data for detailed order flow
      const microResponse = await smartDataService.getMicrostructureData(instrumentToken, 12);
      if (microResponse.status === 'success' && microResponse.data.length > 0) {
        setHistoricalData(microResponse.data);
        setDataSource('historical');
        
        // Use latest price as center
        const latestPrice = microResponse.data[microResponse.data.length - 1].price;
        setCenterPrice(latestPrice);
        
        // Generate order flow data from microstructure data
        generateOrderFlowFromHistorical(microResponse.data);
        console.log('✅ Using microstructure data for order flow');
        return;
      }

      // Fallback to regular OHLCV data
      const smartResponse = await smartDataService.getSmartData(instrumentToken, '1minute', 1);
      if (smartResponse.status === 'success' && smartResponse.data.length > 0) {
        setHistoricalData(smartResponse.data);
        setDataSource('historical');
        
        // Use latest close price as center
        const latestCandle = smartResponse.data[smartResponse.data.length - 1];
        setCenterPrice(latestCandle.close);
        
        // Generate basic order flow from OHLCV
        generateOrderFlowFromCandles(smartResponse.data);
        console.log('✅ Using historical OHLCV data for order flow');
        return;
      }

      console.warn('⚠️ No historical data available, using simulated data');
      setDataSource('simulated');
      
    } catch (error) {
      console.error('❌ Failed to fetch historical data:', error);
      setDataSource('simulated');
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [instrumentToken]);

  // Generate order flow data from microstructure data
  const generateOrderFlowFromHistorical = useCallback((microData: any[]) => {
    if (!microData.length) return;

    const currentPrice = microData[microData.length - 1].price;
    const levels: OrderFlowLevel[] = [];
    
    // Create price levels around current price
    const tickSize = 0.05;
    for (let i = -maxLevels/2; i <= maxLevels/2; i++) {
      const price = currentPrice + (i * tickSize);
      
      // Aggregate volume from microstructure data at this price level
      const tradesAtPrice = microData.filter(d => 
        Math.abs(d.price - price) < tickSize/2
      );
      
      const totalVolume = tradesAtPrice.reduce((sum, t) => sum + t.volume, 0);
      const bidVolume = totalVolume * (0.4 + Math.random() * 0.2); // 40-60% bid
      const askVolume = totalVolume - bidVolume;
      
      levels.push({
        price,
        bidVolume: Math.round(bidVolume),
        askVolume: Math.round(askVolume),
        bidOrders: Math.max(1, Math.round(bidVolume / 100)),
        askOrders: Math.max(1, Math.round(askVolume / 100)),
        totalVolume: Math.round(totalVolume),
        imbalance: Math.round(bidVolume - askVolume),
        cumulativeDelta: 0,
        buyVolume: Math.round(bidVolume),
        sellVolume: Math.round(askVolume)
      });
    }

    // Calculate cumulative delta
    let cumulativeDelta = 0;
    levels.forEach(level => {
      cumulativeDelta += level.imbalance;
      level.cumulativeDelta = cumulativeDelta;
    });

    // Create mock time and sales from recent microstructure data
    const timeAndSales = microData.slice(-50).map(d => ({
      time: d.timestamp,
      price: d.price,
      volume: d.volume,
      side: (Math.random() > 0.5 ? 'buy' : 'sell') as 'buy' | 'sell',
      aggressive: Math.random() > 0.3
    }));

    // Create mock volume profile
    const volumeProfile = levels.map(level => ({
      price: level.price,
      volume: level.totalVolume,
      buyVolume: level.buyVolume || 0,
      sellVolume: level.sellVolume || 0,
      trades: level.bidOrders + level.askOrders,
      vwap: level.price,
      isPOC: level.totalVolume === Math.max(...levels.map(l => l.totalVolume))
    }));

    const orderFlow: OrderFlowData = {
      ltp: currentPrice,
      levels,
      timeAndSales,
      volumeProfile,
      netDelta: levels.reduce((sum, l) => sum + l.imbalance, 0),
      cumulativeDelta,
      totalBuyVolume: levels.reduce((sum, l) => sum + (l.buyVolume || 0), 0),
      totalSellVolume: levels.reduce((sum, l) => sum + (l.sellVolume || 0), 0),
      avgTradeSize: Math.round(levels.reduce((sum, l) => sum + l.totalVolume, 0) / levels.length),
      marketImbalance: 0.05 + (Math.random() - 0.5) * 0.1,
      lastUpdate: new Date().toISOString()
    };

    setOrderFlowData(orderFlow);
  }, [maxLevels]);

  // Generate order flow data from OHLCV candles
  const generateOrderFlowFromCandles = useCallback((candles: any[]) => {
    if (!candles.length) return;
    
    const latestCandle = candles[candles.length - 1];
    const currentPrice = latestCandle.close;
    const levels: OrderFlowLevel[] = [];
    
    // Create price levels around current price
    const tickSize = 0.05;
    for (let i = -maxLevels/2; i <= maxLevels/2; i++) {
      const price = currentPrice + (i * tickSize);
      
      // Estimate volume based on proximity to OHLC prices
      let volumeWeight = 0.1; // Base volume
      
      if (Math.abs(price - latestCandle.close) < tickSize) volumeWeight += 0.3;
      if (Math.abs(price - latestCandle.open) < tickSize) volumeWeight += 0.2;
      if (Math.abs(price - latestCandle.high) < tickSize) volumeWeight += 0.2;
      if (Math.abs(price - latestCandle.low) < tickSize) volumeWeight += 0.2;
      
      const totalVolume = Math.round(latestCandle.volume * volumeWeight);
      const bidVolume = totalVolume * (0.4 + Math.random() * 0.2);
      const askVolume = totalVolume - bidVolume;
      
      levels.push({
        price,
        bidVolume: Math.round(bidVolume),
        askVolume: Math.round(askVolume),
        bidOrders: Math.max(1, Math.round(bidVolume / 100)),
        askOrders: Math.max(1, Math.round(askVolume / 100)),
        totalVolume: Math.round(totalVolume),
        imbalance: Math.round(bidVolume - askVolume),
        cumulativeDelta: 0,
        buyVolume: Math.round(bidVolume),
        sellVolume: Math.round(askVolume)
      });
    }

    // Calculate cumulative delta
    let cumulativeDelta = 0;
    levels.forEach(level => {
      cumulativeDelta += level.imbalance;
      level.cumulativeDelta = cumulativeDelta;
    });

    // Create mock time and sales
    const timeAndSales = candles.slice(-10).map(candle => ({
      time: candle.timestamp,
      price: candle.close,
      volume: Math.round(candle.volume / 10),
      side: (candle.close > candle.open ? 'buy' : 'sell') as 'buy' | 'sell',
      aggressive: true
    }));

    // Create volume profile
    const volumeProfile = levels.map(level => ({
      price: level.price,
      volume: level.totalVolume,
      buyVolume: level.buyVolume || 0,
      sellVolume: level.sellVolume || 0,
      trades: level.bidOrders + level.askOrders,
      vwap: level.price,
      isPOC: level.totalVolume === Math.max(...levels.map(l => l.totalVolume))
    }));

    const orderFlow: OrderFlowData = {
      ltp: currentPrice,
      levels,
      timeAndSales,
      volumeProfile,
      netDelta: levels.reduce((sum, l) => sum + l.imbalance, 0),
      cumulativeDelta,
      totalBuyVolume: levels.reduce((sum, l) => sum + (l.buyVolume || 0), 0),
      totalSellVolume: levels.reduce((sum, l) => sum + (l.sellVolume || 0), 0),
      avgTradeSize: Math.round(levels.reduce((sum, l) => sum + l.totalVolume, 0) / levels.length),
      marketImbalance: (latestCandle.close - latestCandle.open) / latestCandle.open,
      lastUpdate: new Date().toISOString()
    };

    setOrderFlowData(orderFlow);
  }, [maxLevels]);

  // Enhanced volume intensity calculation
  const getVolumeIntensity = useCallback((volume: number, maxVolume: number): number => {
    if (maxVolume === 0) return 0;
    return Math.min((volume / maxVolume) * 100, 100);
  }, []);

  // Professional footprint color calculation
  const getFootprintColor = useCallback((buyVol: number, sellVol: number, maxVolume: number): string => {
    if (buyVol === 0 && sellVol === 0) return 'transparent';
    
    const totalVol = buyVol + sellVol;
    const buyRatio = totalVol > 0 ? buyVol / totalVol : 0.5;
    const intensity = Math.min((totalVol / maxVolume) * 0.8, 0.8);
    
    if (buyRatio > 0.65) {
      // Strong buying pressure - bright green
      return `rgba(34, 197, 94, ${intensity})`;
    } else if (buyRatio < 0.35) {
      // Strong selling pressure - bright red
      return `rgba(239, 68, 68, ${intensity})`;
    } else {
      // Neutral - gray
      return `rgba(107, 114, 128, ${intensity * 0.5})`;
    }
  }, []);

  // DOM volume color calculation
  const getDOMVolumeColor = useCallback((volume: number, side: 'bid' | 'ask', intensity: number): string => {
    if (volume === 0) return 'transparent';
    
    const alpha = Math.max(0.3, Math.min(0.8, intensity / 100));
    
    if (side === 'bid') {
      return `rgba(34, 197, 94, ${alpha})`;
    } else {
      return `rgba(239, 68, 68, ${alpha})`;
    }
  }, []);

  // WebSocket connection with proper error handling and backoff
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const maxReconnectAttempts = 5;
  const baseReconnectDelay = 1000; // 1 second

  const connectWebSocket = useCallback(() => {
    // Prevent multiple simultaneous connection attempts
    if (wsRef.current?.readyState === WebSocket.CONNECTING || wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    // Clear any existing reconnection timeout
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    try {
      console.log(`Attempting WebSocket connection (attempt ${reconnectAttemptsRef.current + 1}/${maxReconnectAttempts})`);
      wsRef.current = new WebSocket(`ws://localhost:8000/ws/orderflow/${instrumentToken}`);
      
      wsRef.current.onopen = () => {
        setIsConnected(true);
        reconnectAttemptsRef.current = 0; // Reset on successful connection
        console.log('Enhanced Order flow WebSocket connected');
      };
      
      wsRef.current.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          setOrderFlowData(data);
          
          // Auto-center on LTP
          if (data.ltp && !centerPrice) {
            setCenterPrice(data.ltp);
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };
      
      wsRef.current.onclose = (event) => {
        setIsConnected(false);
        console.log(`Enhanced Order flow WebSocket disconnected (code: ${event.code})`);
        
        // Only attempt reconnection if it wasn't a manual close and we haven't exceeded max attempts
        if (event.code !== 1000 && reconnectAttemptsRef.current < maxReconnectAttempts) {
          const delay = baseReconnectDelay * Math.pow(2, reconnectAttemptsRef.current);
          console.log(`Reconnecting in ${delay}ms...`);
          
          reconnectTimeoutRef.current = setTimeout(() => {
            reconnectAttemptsRef.current++;
            connectWebSocket();
          }, delay);
        } else if (reconnectAttemptsRef.current >= maxReconnectAttempts) {
          console.warn('Max reconnection attempts reached. Falling back to historical data.');
        }
      };
      
      wsRef.current.onerror = (error) => {
        console.error('Enhanced Order flow WebSocket error:', error);
        setIsConnected(false);
      };
    } catch (error) {
      console.error('Failed to create WebSocket:', error);
      setIsConnected(false);
    }
  }, [instrumentToken, centerPrice]);

  useEffect(() => {
    // Try live data first, fallback to historical if not available
    let connectionTimeout: NodeJS.Timeout;
    
    const initializeData = async () => {
      // Try connecting to live WebSocket
      connectWebSocket();
      
      // If no live connection after 5 seconds, use historical data
      connectionTimeout = setTimeout(async () => {
        if (!isConnected) {
          console.log('⚠️ Live data not available, falling back to historical data');
          await fetchHistoricalData();
        }
      }, 5000);
    };

    initializeData();
    
    return () => {
      // Clear connection timeout
      if (connectionTimeout) clearTimeout(connectionTimeout);
      
      // Clear reconnection timeout
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
        reconnectTimeoutRef.current = null;
      }
      
      // Close WebSocket connection
      if (wsRef.current) {
        wsRef.current.close(1000, 'Component unmounting');
        wsRef.current = null;
      }
      
      // Reset reconnection attempts
      reconnectAttemptsRef.current = 0;
    };
  }, [connectWebSocket, fetchHistoricalData, isConnected]);

  // Generate price levels around center price
  const generatePriceLevels = useCallback(() => {
    if (!centerPrice || !orderFlowData) return [];
    
    const tickSize = 0.05; // NIFTY tick size
    const levels = [];
    
    for (let i = -maxLevels/2; i <= maxLevels/2; i++) {
      const price = centerPrice + (i * tickSize);
      const levelData = orderFlowData.levels.find(l => Math.abs(l.price - price) < tickSize/2);
      
      levels.push({
        price: price,
        bidVolume: levelData?.bidVolume || 0,
        askVolume: levelData?.askVolume || 0,
        bidOrders: levelData?.bidOrders || 0,
        askOrders: levelData?.askOrders || 0,
        totalVolume: levelData?.totalVolume || 0,
        imbalance: levelData?.imbalance || 0,
        cumulativeDelta: levelData?.cumulativeDelta || 0,
        buyFootprint: levelData?.buyVolume || 0,
        sellFootprint: levelData?.sellVolume || 0,
        footprintImbalance: levelData?.imbalance || 0,
      });
    }
    
    return levels.reverse(); // Show highest prices at top
  }, [centerPrice, orderFlowData, maxLevels]);

  const priceLevels = generatePriceLevels();
  const maxVolume = priceLevels.reduce((max, level) => Math.max(max, level.bidVolume, level.askVolume, level.totalVolume), 0);

  if (!orderFlowData) {
    return (
      <div className="bg-gray-900 border border-gray-700 rounded-lg p-8 text-center">
        <Activity className="h-8 w-8 mx-auto mb-4 text-gray-400 animate-pulse" />
        <p className="text-gray-400">Connecting to enhanced order flow...</p>
      </div>
    );
  }

  return (
    <div 
      ref={containerRef}
      className={`bg-gray-900 border border-gray-700 rounded-lg overflow-hidden ${
        isFullscreen ? 'fixed inset-0 z-50' : ''
      }`}
      style={{ height: isFullscreen ? '100vh' : height }}
    >
      {/* Enhanced Header with Tabs */}
      <div className="bg-gray-800 border-b border-gray-700">
        <div className="p-3 flex justify-between items-center">
          <div className="flex items-center space-x-4">
            <h3 className="text-white font-bold text-lg">{symbol} Professional Order Flow</h3>
            <div className={`flex items-center space-x-2 text-xs ${isConnected ? 'text-green-400' : 'text-red-400'}`}>
              <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-400' : 'bg-red-400'} animate-pulse`} />
              <span className="font-semibold">{isConnected ? 'LIVE' : 'DISCONNECTED'}</span>
            </div>
            <div className={`text-xs px-2 py-1 rounded ${
              dataSource === 'live' ? 'text-green-400 bg-green-900' :
              dataSource === 'historical' ? 'text-blue-400 bg-blue-900' :
              'text-yellow-400 bg-yellow-900'
            } bg-opacity-30`}>
              {dataSource === 'live' ? '🔴 LIVE DATA' :
               dataSource === 'historical' ? '📊 HISTORICAL' :
               '🔄 SIMULATED'}
            </div>
            {orderFlowData && (
              <div className="text-xs text-gray-400 bg-gray-700 px-2 py-1 rounded">
                LTP: <span className="text-yellow-300 font-mono font-bold">{formatPrice(orderFlowData.ltp)}</span>
              </div>
            )}
          </div>
          
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setShowSettings(!showSettings)}
              className="p-2 hover:bg-gray-700 rounded-lg text-gray-400 hover:text-white transition-colors"
            >
              <Settings className="h-4 w-4" />
            </button>
            <button
              onClick={() => setIsFullscreen(!isFullscreen)}
              className="p-2 hover:bg-gray-700 rounded-lg text-gray-400 hover:text-white transition-colors"
            >
              {isFullscreen ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
            </button>
          </div>
        </div>
        
        {/* Professional Tab Navigation */}
        <div className="flex border-t border-gray-700">
          <button
            onClick={() => setActiveTab('dom')}
            className={`flex-1 px-4 py-3 text-sm font-medium transition-colors ${
              activeTab === 'dom' 
                ? 'bg-blue-600 text-white border-b-2 border-blue-400' 
                : 'text-gray-400 hover:text-white hover:bg-gray-700'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <BarChart3 className="h-4 w-4" />
              <span>DOM</span>
            </div>
            <div className="text-xs opacity-75 mt-1">Depth of Market</div>
          </button>
          
          <button
            onClick={() => setActiveTab('footprint')}
            className={`flex-1 px-4 py-3 text-sm font-medium transition-colors ${
              activeTab === 'footprint' 
                ? 'bg-blue-600 text-white border-b-2 border-blue-400' 
                : 'text-gray-400 hover:text-white hover:bg-gray-700'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <Activity className="h-4 w-4" />
              <span>FOOTPRINT</span>
            </div>
            <div className="text-xs opacity-75 mt-1">Execution Analysis</div>
          </button>
          
          <button
            onClick={() => setActiveTab('chart')}
            className={`flex-1 px-4 py-3 text-sm font-medium transition-colors ${
              activeTab === 'chart' 
                ? 'bg-blue-600 text-white border-b-2 border-blue-400' 
                : 'text-gray-400 hover:text-white hover:bg-gray-700'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <TrendingDown className="h-4 w-4" />
              <span>CHART</span>
            </div>
            <div className="text-xs opacity-75 mt-1">Professional Footprint</div>
          </button>
          
          <button
            onClick={() => setActiveTab('hybrid')}
            className={`flex-1 px-4 py-3 text-sm font-medium transition-colors ${
              activeTab === 'hybrid' 
                ? 'bg-blue-600 text-white border-b-2 border-blue-400' 
                : 'text-gray-400 hover:text-white hover:bg-gray-700'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <TrendingUp className="h-4 w-4" />
              <span>HYBRID</span>
            </div>
            <div className="text-xs opacity-75 mt-1">Combined View</div>
          </button>

          <button
            onClick={() => setActiveTab('signals')}
            className={`flex-1 px-4 py-3 text-sm font-medium transition-colors ${
              activeTab === 'signals' 
                ? 'bg-blue-600 text-white border-b-2 border-blue-400' 
                : 'text-gray-400 hover:text-white hover:bg-gray-700'
            }`}
          >
            <div className="flex items-center justify-center space-x-2">
              <Target className="h-4 w-4" />
              <span>SIGNALS</span>
            </div>
            <div className="text-xs opacity-75 mt-1">Trading Signals</div>
          </button>
        </div>
      </div>

      <div className="flex h-full">
        {/* Enhanced Volume Profile */}
        {showVolumeProfile && (
          <div className="w-32 bg-gray-850 border-r border-gray-700">
            <div className="text-xs font-bold text-gray-300 p-2 border-b border-gray-700 text-center bg-gray-800">
              VOLUME PROFILE
            </div>
            <div className="relative overflow-hidden">
              {orderFlowData.volumeProfile.slice(0, maxLevels).map((profile, index) => {
                const maxVol = Math.max(...orderFlowData.volumeProfile.map(p => p.volume));
                const volumeWidth = maxVol > 0 ? (profile.volume / maxVol) * 100 : 0;
                const buyRatio = profile.volume > 0 ? (profile.buyVolume / profile.volume) * 100 : 50;
                const isPOC = profile.isPOC || false;
                
                return (
                  <div key={index} className={`relative h-7 border-b border-gray-800 flex items-center text-xs ${isPOC ? 'border-yellow-500 bg-yellow-900 bg-opacity-20' : ''}`}>
                    {/* Total volume background */}
                    <div 
                      className="absolute left-0 h-full bg-gray-600 opacity-20"
                      style={{ width: `${volumeWidth}%` }}
                    />
                    
                    {/* Buy volume (green) */}
                    <div 
                      className="absolute left-0 h-full bg-green-500"
                      style={{ 
                        width: `${(volumeWidth * buyRatio) / 100}%`,
                        opacity: 0.7
                      }}
                    />
                    
                    {/* Sell volume (red) */}
                    <div 
                      className="absolute h-full bg-red-500"
                      style={{ 
                        left: `${(volumeWidth * buyRatio) / 100}%`,
                        width: `${volumeWidth * (100 - buyRatio) / 100}%`,
                        opacity: 0.7
                      }}
                    />
                    
                    {/* Volume label */}
                    <span className="relative z-10 text-gray-200 font-mono text-xs px-1 truncate font-semibold">
                      {formatVolume(profile.volume)}
                    </span>
                    
                    {/* POC indicator */}
                    {isPOC && (
                      <div className="absolute right-1 top-1 w-1 h-1 bg-yellow-400 rounded-full"></div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Dynamic Content Based on Active Tab */}
        {activeTab === 'dom' && (
          <DOMView
            orderFlowData={orderFlowData}
            priceLevels={priceLevels}
            formatPrice={formatPrice}
            formatVolume={formatVolume}
            getDOMVolumeColor={getDOMVolumeColor}
            getVolumeIntensity={getVolumeIntensity}
            maxVolume={maxVolume}
          />
        )}
        
        {activeTab === 'footprint' && (
          <FootprintView
            orderFlowData={orderFlowData}
            priceLevels={priceLevels}
            formatPrice={formatPrice}
            formatVolume={formatVolume}
            getDOMVolumeColor={getDOMVolumeColor}
            getVolumeIntensity={getVolumeIntensity}
            maxVolume={maxVolume}
            symbol={symbol}
          />
        )}
        
        {activeTab === 'chart' && (
          <div className="flex-1 overflow-hidden">
            {orderFlowData ? (
              <FootprintChart
                symbol={symbol}
                height="calc(100% - 40px)"
                data={convertToFootprintData(orderFlowData, priceLevels)}
                tickSize={0.05}
              />
            ) : (
              <div className="flex-1 flex items-center justify-center text-gray-400">
                <div className="text-center">
                  <BarChart3 className="w-12 h-12 mx-auto mb-4 opacity-50" />
                  <p>Loading Professional Footprint Chart...</p>
                </div>
              </div>
            )}
          </div>
        )}
        
        {activeTab === 'signals' && (
          <OrderFlowSignalGenerator
            orderFlowData={orderFlowData}
            priceLevels={priceLevels}
            historicalData={historicalData}
            symbol={symbol}
            formatPrice={formatPrice}
            formatVolume={formatVolume}
          />
        )}

        {activeTab === 'hybrid' && (
          <HybridView
            orderFlowData={orderFlowData}
            priceLevels={priceLevels}
            formatPrice={formatPrice}
            formatVolume={formatVolume}
            getDOMVolumeColor={getDOMVolumeColor}
            getVolumeIntensity={getVolumeIntensity}
            getFootprintColor={getFootprintColor}
            maxVolume={maxVolume}
          />
        )}

        {/* Enhanced Time & Sales */}
        {showTimeAndSales && (
          <div className="w-48 bg-gray-850 border-l border-gray-700">
            <div className="text-xs font-bold text-gray-300 p-2 border-b border-gray-700 text-center bg-gray-800">
              TIME & SALES
            </div>
            <div className="text-xs font-semibold text-gray-400 border-b border-gray-700 grid grid-cols-3 bg-gray-800">
              <div className="p-1 text-center border-r border-gray-700">TIME</div>
              <div className="p-1 text-center border-r border-gray-700">PRICE</div>
              <div className="p-1 text-center">SIZE</div>
            </div>
            <div className="overflow-y-auto" style={{ height: 'calc(100% - 64px)' }}>
              {orderFlowData.timeAndSales.slice(0, 50).map((trade, index) => {
                const time = new Date(trade.time);
                const sideColor = trade.side === 'buy' ? 'text-green-400' : 
                                trade.side === 'sell' ? 'text-red-400' : 'text-gray-400';
                
                return (
                  <div key={index} className="grid grid-cols-3 border-b border-gray-800 hover:bg-gray-800 transition-colors">
                    <div className="p-1 text-center border-r border-gray-700 text-gray-400 text-xs">
                      {time.toLocaleTimeString('en-US', { 
                        hour12: false, 
                        hour: '2-digit', 
                        minute: '2-digit', 
                        second: '2-digit' 
                      })}
                    </div>
                    <div className={`p-1 text-center border-r border-gray-700 font-mono font-semibold text-xs ${sideColor}`}>
                      {formatPrice(trade.price)}
                    </div>
                    <div className={`p-1 text-center font-mono font-semibold ${sideColor}`}>
                      {formatVolume(trade.volume)}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Enhanced Market Stats Footer */}
      <div className="bg-gray-800 border-t border-gray-700 p-2 flex justify-between items-center text-xs">
        <div className="flex space-x-6 text-gray-400">
          <span>Buy Vol: <span className="text-green-400 font-bold">{formatVolume(orderFlowData.totalBuyVolume)}</span></span>
          <span>Sell Vol: <span className="text-red-400 font-bold">{formatVolume(orderFlowData.totalSellVolume)}</span></span>
          <span>Net Δ: <span className={orderFlowData.netDelta >= 0 ? 'text-green-400' : 'text-red-400'}>
            {orderFlowData.netDelta >= 0 ? '+' : ''}{formatVolume(orderFlowData.netDelta)}
          </span></span>
        </div>
        <div className="flex space-x-6 text-gray-400">
          <span>Cum Δ: <span className={orderFlowData.cumulativeDelta >= 0 ? 'text-green-400' : 'text-red-400'}>
            {orderFlowData.cumulativeDelta >= 0 ? '+' : ''}{formatVolume(orderFlowData.cumulativeDelta)}
          </span></span>
          <span>Avg Size: <span className="text-blue-400 font-semibold">{formatVolume(orderFlowData.avgTradeSize)}</span></span>
          <span>Imbalance: <span className={orderFlowData.marketImbalance >= 0 ? 'text-green-400' : 'text-red-400'}>
            {(orderFlowData.marketImbalance * 100).toFixed(1)}%
          </span></span>
          <span className="text-blue-400 font-semibold">Active: {activeTab.toUpperCase()}</span>
        </div>
      </div>
    </div>
  );
};

export default ProfessionalOrderFlow;
