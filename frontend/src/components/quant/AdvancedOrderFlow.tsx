import React, { useState, useEffect, useRef, useCallback } from 'react';
import { 
  BarChart3,
  Settings,
  Maximize2,
  Minimize2
} from 'lucide-react';

// Types for advanced order flow
interface OrderFlowLevel {
  price: number;
  bidVolume: number;
  askVolume: number;
  bidOrders: number;
  askOrders: number;
  totalVolume: number;
  imbalance: number;
  cumulativeDelta: number;
  timestamp: string;
}

interface TimeAndSales {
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
}

interface OrderFlowData {
  instrument_token: number;
  symbol: string;
  ltp: number;
  levels: OrderFlowLevel[];
  timeAndSales: TimeAndSales[];
  volumeProfile: VolumeProfile[];
  totalBuyVolume: number;
  totalSellVolume: number;
  netDelta: number;
  cumulativeDelta: number;
  avgTradeSize: number;
  marketImbalance: number;
}

interface AdvancedOrderFlowProps {
  instrumentToken?: number;
  symbol?: string;
  maxLevels?: number;
  enableVolumeProfile?: boolean;
  enableTimeAndSales?: boolean;
}

const AdvancedOrderFlow: React.FC<AdvancedOrderFlowProps> = ({
  instrumentToken = 256265,
  symbol = 'NIFTY',
  maxLevels = 20,
  enableVolumeProfile = true,
  enableTimeAndSales = true
}) => {
  const [orderFlowData, setOrderFlowData] = useState<OrderFlowData | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [centerPrice, setCenterPrice] = useState<number | null>(null);
  const [showSettings, setShowSettings] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  
  const containerRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const maxReconnectAttempts = 5;
  const baseReconnectDelay = 1000; // 1 second

  // WebSocket connection for real-time order flow with proper error handling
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
      console.log(`Attempting Order flow WebSocket connection (attempt ${reconnectAttemptsRef.current + 1}/${maxReconnectAttempts})`);
      wsRef.current = new WebSocket(`ws://localhost:8000/ws/orderflow/${instrumentToken}`);
      
      wsRef.current.onopen = () => {
        setIsConnected(true);
        reconnectAttemptsRef.current = 0; // Reset on successful connection
        console.log('Order flow WebSocket connected');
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
        console.log(`Order flow WebSocket disconnected (code: ${event.code})`);
        
        // Only attempt reconnection if it wasn't a manual close and we haven't exceeded max attempts
        if (event.code !== 1000 && reconnectAttemptsRef.current < maxReconnectAttempts) {
          const delay = baseReconnectDelay * Math.pow(2, reconnectAttemptsRef.current);
          console.log(`Reconnecting in ${delay}ms...`);
          
          reconnectTimeoutRef.current = setTimeout(() => {
            reconnectAttemptsRef.current++;
            connectWebSocket();
          }, delay);
        } else if (reconnectAttemptsRef.current >= maxReconnectAttempts) {
          console.warn('Max reconnection attempts reached for Order flow WebSocket.');
        }
      };
      
      wsRef.current.onerror = (error) => {
        console.error('Order flow WebSocket error:', error);
        setIsConnected(false);
      };
    } catch (error) {
      console.error('Failed to create Order flow WebSocket:', error);
      setIsConnected(false);
    }
  }, [instrumentToken, centerPrice]);

  useEffect(() => {
    connectWebSocket();
    
    return () => {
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
  }, [connectWebSocket]);

  // Calculate price levels around center
  const generatePriceLevels = useCallback(() => {
    if (!centerPrice || !orderFlowData) return [];
    
    const tickSize = symbol === 'NIFTY' ? 0.05 : 0.05; // Adjust based on instrument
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
        timestamp: levelData?.timestamp || new Date().toISOString()
      });
    }
    
    return levels.reverse(); // Highest price at top
  }, [centerPrice, orderFlowData, maxLevels, symbol]);

  // Color intensity calculation
  const getVolumeIntensity = (volume: number, maxVolume: number) => {
    const intensity = maxVolume > 0 ? volume / maxVolume : 0;
    return Math.min(intensity * 100, 100);
  };

  // Get color for volume cells
  const getVolumeColor = (volume: number, side: 'bid' | 'ask', intensity: number) => {
    const alpha = Math.max(0.1, intensity / 100);
    
    if (side === 'bid') {
      return `rgba(34, 197, 94, ${alpha})`; // Green for bids
    } else {
      return `rgba(239, 68, 68, ${alpha})`; // Red for asks
    }
  };

  // Format large numbers
  const formatVolume = (volume: number) => {
    if (volume >= 1000000) return `${(volume / 1000000).toFixed(1)}M`;
    if (volume >= 1000) return `${(volume / 1000).toFixed(1)}K`;
    return volume.toString();
  };

  const priceLevels = generatePriceLevels();
  const maxVolume = Math.max(...priceLevels.map(l => Math.max(l.bidVolume, l.askVolume)));

  return (
    <div 
      ref={containerRef}
      className={`bg-gray-900 border border-gray-700 rounded-lg ${
        isFullscreen ? 'fixed inset-0 z-50' : 'h-screen max-h-[800px]'
      }`}
    >
      {/* Header */}
      <div className="bg-gray-800 px-4 py-3 border-b border-gray-700 flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <h3 className="text-lg font-semibold text-white flex items-center space-x-2">
            <BarChart3 className="h-5 w-5 text-blue-400" />
            <span>Order Flow - {symbol}</span>
          </h3>
          
          <div className={`flex items-center space-x-2 px-2 py-1 rounded-full text-xs ${
            isConnected ? 'bg-green-900 text-green-300' : 'bg-red-900 text-red-300'
          }`}>
            <div className={`w-2 h-2 rounded-full ${
              isConnected ? 'bg-green-400 animate-pulse' : 'bg-red-400'
            }`} />
            <span>{isConnected ? 'LIVE' : 'DISCONNECTED'}</span>
          </div>
        </div>
        
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setShowSettings(!showSettings)}
            className="p-2 hover:bg-gray-700 rounded-lg text-gray-400 hover:text-white"
          >
            <Settings className="h-4 w-4" />
          </button>
          <button
            onClick={() => setIsFullscreen(!isFullscreen)}
            className="p-2 hover:bg-gray-700 rounded-lg text-gray-400 hover:text-white"
          >
            {isFullscreen ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
          </button>
        </div>
      </div>

      <div className="flex h-full">
        {/* Volume Profile (Left Side) */}
        {enableVolumeProfile && orderFlowData && (
          <div className="w-32 bg-gray-850 border-r border-gray-700">
            <div className="text-xs font-semibold text-gray-400 p-2 border-b border-gray-700 text-center">
              VOLUME PROFILE
            </div>
            <div className="relative h-full overflow-hidden">
              {orderFlowData.volumeProfile.map((profile, index) => {
                const volumeWidth = maxVolume > 0 ? (profile.volume / maxVolume) * 100 : 0;
                return (
                  <div key={index} className="relative h-8 border-b border-gray-800 flex items-center">
                    <div 
                      className="bg-blue-500 bg-opacity-40 h-full"
                      style={{ width: `${volumeWidth}%` }}
                    />
                    <span className="absolute left-1 text-xs text-gray-300 z-10">
                      {formatVolume(profile.volume)}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Main Order Flow Ladder */}
        <div className="flex-1 overflow-hidden">
          {/* Column Headers */}
          <div className="bg-gray-800 border-b border-gray-700 grid grid-cols-6 text-xs font-semibold text-gray-400">
            <div className="p-2 text-center border-r border-gray-700">BID SIZE</div>
            <div className="p-2 text-center border-r border-gray-700">BID ORDERS</div>
            <div className="p-2 text-center border-r border-gray-700 bg-gray-750">PRICE</div>
            <div className="p-2 text-center border-r border-gray-700">ASK SIZE</div>
            <div className="p-2 text-center border-r border-gray-700">ASK ORDERS</div>
            <div className="p-2 text-center">IMBALANCE</div>
          </div>

          {/* Price Levels */}
          <div className="overflow-y-auto h-full">
            {priceLevels.map((level, index) => {
              const isLTP = orderFlowData && Math.abs(level.price - orderFlowData.ltp) < 0.025;
              const bidIntensity = getVolumeIntensity(level.bidVolume, maxVolume);
              const askIntensity = getVolumeIntensity(level.askVolume, maxVolume);
              
              return (
                <div 
                  key={index}
                  className={`grid grid-cols-6 border-b border-gray-800 h-8 text-xs ${
                    isLTP ? 'bg-yellow-900 bg-opacity-20 border-yellow-600' : ''
                  }`}
                >
                  {/* Bid Volume */}
                  <div 
                    className="p-1 text-right border-r border-gray-700 flex items-center justify-end font-mono"
                    style={{ 
                      backgroundColor: level.bidVolume > 0 ? getVolumeColor(level.bidVolume, 'bid', bidIntensity) : 'transparent'
                    }}
                  >
                    {level.bidVolume > 0 && (
                      <span className="text-green-300 font-semibold">
                        {formatVolume(level.bidVolume)}
                      </span>
                    )}
                  </div>
                  
                  {/* Bid Orders */}
                  <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center text-gray-400">
                    {level.bidOrders > 0 && level.bidOrders}
                  </div>
                  
                  {/* Price */}
                  <div className={`p-1 text-center border-r border-gray-700 flex items-center justify-center font-mono font-semibold ${
                    isLTP ? 'text-yellow-300 bg-yellow-900 bg-opacity-30' : 'text-white bg-gray-750'
                  }`}>
                    {level.price.toFixed(2)}
                  </div>
                  
                  {/* Ask Volume */}
                  <div 
                    className="p-1 text-left border-r border-gray-700 flex items-center justify-start font-mono"
                    style={{ 
                      backgroundColor: level.askVolume > 0 ? getVolumeColor(level.askVolume, 'ask', askIntensity) : 'transparent'
                    }}
                  >
                    {level.askVolume > 0 && (
                      <span className="text-red-300 font-semibold">
                        {formatVolume(level.askVolume)}
                      </span>
                    )}
                  </div>
                  
                  {/* Ask Orders */}
                  <div className="p-1 text-center border-r border-gray-700 flex items-center justify-center text-gray-400">
                    {level.askOrders > 0 && level.askOrders}
                  </div>
                  
                  {/* Imbalance */}
                  <div className={`p-1 text-center flex items-center justify-center font-mono text-xs ${
                    level.imbalance > 0 ? 'text-green-400' : level.imbalance < 0 ? 'text-red-400' : 'text-gray-400'
                  }`}>
                    {level.imbalance !== 0 && (level.imbalance > 0 ? '+' : '') + level.imbalance.toFixed(1)}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Time & Sales (Right Side) */}
        {enableTimeAndSales && orderFlowData && (
          <div className="w-56 bg-gray-850 border-l border-gray-700">
            <div className="text-xs font-semibold text-gray-400 p-2 border-b border-gray-700 text-center">
              TIME & SALES
            </div>
            
            {/* T&S Header */}
            <div className="bg-gray-800 border-b border-gray-700 grid grid-cols-4 text-xs font-semibold text-gray-400">
              <div className="p-1 text-center">TIME</div>
              <div className="p-1 text-center">PRICE</div>
              <div className="p-1 text-center">SIZE</div>
              <div className="p-1 text-center">SIDE</div>
            </div>
            
            {/* T&S Data */}
            <div className="overflow-y-auto h-full">
              {orderFlowData.timeAndSales.slice(0, 100).map((trade, index) => (
                <div key={index} className="grid grid-cols-4 border-b border-gray-800 text-xs">
                  <div className="p-1 text-center text-gray-400 font-mono">
                    {new Date(trade.time).toLocaleTimeString('en-US', { 
                      hour12: false, 
                      hour: '2-digit', 
                      minute: '2-digit', 
                      second: '2-digit' 
                    })}
                  </div>
                  <div className={`p-1 text-center font-mono font-semibold ${
                    trade.side === 'buy' ? 'text-green-300' : 
                    trade.side === 'sell' ? 'text-red-300' : 'text-gray-300'
                  }`}>
                    {trade.price.toFixed(2)}
                  </div>
                  <div className="p-1 text-center font-mono text-gray-300">
                    {formatVolume(trade.volume)}
                  </div>
                  <div className={`p-1 text-center text-xs font-semibold ${
                    trade.side === 'buy' ? 'text-green-400' : 
                    trade.side === 'sell' ? 'text-red-400' : 'text-gray-400'
                  }`}>
                    {trade.aggressive ? (trade.side === 'buy' ? '↑' : '↓') : '•'}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Status Bar */}
      <div className="bg-gray-800 border-t border-gray-700 p-2 flex justify-between items-center text-xs">
        <div className="flex space-x-4 text-gray-400">
          {orderFlowData && (
            <>
              <span>Net Delta: <span className={orderFlowData.netDelta >= 0 ? 'text-green-400' : 'text-red-400'}>
                {orderFlowData.netDelta >= 0 ? '+' : ''}{formatVolume(orderFlowData.netDelta)}
              </span></span>
              <span>Cum Delta: <span className={orderFlowData.cumulativeDelta >= 0 ? 'text-green-400' : 'text-red-400'}>
                {orderFlowData.cumulativeDelta >= 0 ? '+' : ''}{formatVolume(orderFlowData.cumulativeDelta)}
              </span></span>
              <span>Avg Size: {formatVolume(orderFlowData.avgTradeSize)}</span>
              <span>Market Imbalance: <span className={orderFlowData.marketImbalance >= 0 ? 'text-green-400' : 'text-red-400'}>
                {(orderFlowData.marketImbalance * 100).toFixed(1)}%
              </span></span>
            </>
          )}
        </div>
        
        <div className="text-gray-500">
          {symbol} • {maxLevels} levels • Real-time
        </div>
      </div>
    </div>
  );
};

export default AdvancedOrderFlow;
