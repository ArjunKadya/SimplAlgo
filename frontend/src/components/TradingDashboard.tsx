import React, { useState, useEffect, useRef, useMemo, useCallback } from 'react';
import { Activity, TrendingUp, TrendingDown, BarChart3, Plus, Minus, Calculator, Zap, Eye } from 'lucide-react';
import TradingViewChart from './charts/TradingViewChart';
import AdvancedOrderFlow from './quant/AdvancedOrderFlow';
import ProfessionalOrderFlow from './charts/ProfessionalOrderFlow';
import MasterSignalDashboard from './signals/MasterSignalDashboard';
import { useAppSelector } from '../store/hooks';
import { 
  selectConnectionStatus
} from '../store/slices/streamingSlice';
import { webSocketService } from '../services/api/enhanced_websocket';
import { smartDataService } from '../services/smartDataService';

interface MarketData {
  symbol: string;
  ltp: number;
  change: number;
  changePercent: number;
  volume: number;
  high: number;
  low: number;
  open: number;
  close: number;
}

interface OrderBookEntry {
  price: number;
  quantity: number;
  orders: number;
}

interface OrderBook {
  bids: OrderBookEntry[];
  asks: OrderBookEntry[];
}

// Advanced Order Types
interface OrderLeg {
  id: string;
  instrument: 'EQUITY' | 'CE' | 'PE';
  symbol: string;
  strike?: number;
  expiry?: string;
  action: 'BUY' | 'SELL';
  quantity: number;
  price: number;
  orderType: 'MARKET' | 'LIMIT' | 'SL' | 'SL-M';
}

interface MultiLegOrder {
  id: string;
  name: string;
  strategy: 'STRADDLE' | 'STRANGLE' | 'SPREAD' | 'BUTTERFLY' | 'CONDOR' | 'CUSTOM';
  legs: OrderLeg[];
  netCredit: number;
  maxRisk: number;
  maxProfit: number;
  breakEven: number[];
}

const TradingDashboard: React.FC = () => {
  const [selectedSymbol, setSelectedSymbol] = useState('NIFTY');
  const [selectedExpiry, setSelectedExpiry] = useState('2024-01-25');
  const [timeframe, setTimeframe] = useState<'1m' | '5m' | '15m' | '1h' | '1d'>('5m');
  const [marketData, setMarketData] = useState<MarketData[]>([]);
  const [orderBook, setOrderBook] = useState<OrderBook>({ bids: [], asks: [] });
  const [isLive, setIsLive] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'orderflow' | 'chart'>('overview');
  const wsRef = useRef<WebSocket | null>(null);

  // Advanced Order Interface State
  const [showAdvancedOrders, setShowAdvancedOrders] = useState(false);
  const [currentOrder, setCurrentOrder] = useState<MultiLegOrder>({
    id: '',
    name: '',
    strategy: 'CUSTOM',
    legs: [],
    netCredit: 0,
    maxRisk: 0,
    maxProfit: 0,
    breakEven: []
  });
  // Removed unused state variables for cleaner code

  // Real-time Streaming State (Consolidated from RealTimeTradingDashboard)
  const [useRealTimeData, setUseRealTimeData] = useState(false);
  const connectionStatus = useAppSelector(selectConnectionStatus);
  // Removed unused selectors to reduce bundle size

  // Watchlist symbols with instrument tokens (memoized to prevent re-renders)
  const watchlistSymbols = useMemo(() => ['NIFTY', 'BANKNIFTY', 'RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK', 'SBIN', 'ITC', 'LT'], []);
  const instrumentTokens = useMemo(() => ({
    'RELIANCE': 738561,
    'TCS': 2953217,
    'INFY': 408065,
    'HDFCBANK': 341249,
    'ICICIBANK': 1270529,
    'SBIN': 779521,
    'ITC': 424961,
    'LT': 2939649,
    'NIFTY': 256265,
    'BANKNIFTY': 260105
  }), []);
  const expiryDates = ['2024-01-25', '2024-02-01', '2024-02-08', '2024-02-15'];

  // Helper function to get instrument token for a symbol
  const getInstrumentToken = useCallback((symbol: string): number => {
    return instrumentTokens[symbol as keyof typeof instrumentTokens] || 256265; // Default to NIFTY
  }, [instrumentTokens]);

  // Fetch real market data using Smart Data Service
  const fetchSmartMarketData = useCallback(async () => {
    try {
      console.log('🔄 Fetching smart market data...');
      
      const marketDataPromises = watchlistSymbols.map(async (symbol) => {
        const instrumentToken = instrumentTokens[symbol as keyof typeof instrumentTokens];
        if (!instrumentToken) return null;

        try {
          const response = await smartDataService.getSmartData(instrumentToken, 'day', 1);
          
          console.log(`📊 Response for ${symbol}:`, response);
          
          if (response.status === 'success' && response.data.length > 0) {
            const latest = response.data[response.data.length - 1];
            const previous = response.data.length > 1 ? response.data[response.data.length - 2] : latest;
            
            const change = latest.close - previous.close;
            const changePercent = (change / previous.close) * 100;
            
            return {
              symbol,
              ltp: latest.close,
              change: change,
              changePercent: changePercent,
              volume: latest.volume,
              high: latest.high,
              low: latest.low,
              open: latest.open,
              close: previous.close
            };
          } else {
            console.warn(`⚠️ Invalid response for ${symbol}:`, response);
          }
        } catch (error) {
          console.warn(`❌ Failed to fetch data for ${symbol}:`, error);
        }
        
        return null;
      });

      const results = await Promise.all(marketDataPromises);
      const validData = results.filter(Boolean) as MarketData[];
      
      if (validData.length > 0) {
        console.log(`✅ Smart market data loaded: ${validData.length} symbols`);
        setMarketData(validData);
      } else {
        console.warn('⚠️ No market data available, using fallback');
        // Keep existing data or provide minimal fallback
      }
      
    } catch (error) {
      console.error('❌ Smart market data fetch failed:', error);
    }
  }, [watchlistSymbols, instrumentTokens]);

  useEffect(() => {
    // Initialize smart market data fetch
    fetchSmartMarketData();
    
    // Set up periodic refresh for market data
    const interval = setInterval(() => {
      fetchSmartMarketData();
    }, 30000); // Refresh every 30 seconds
    
    // Simulate order book data (this can be enhanced later with real order book API)
    setOrderBook({
      bids: [
        { price: 2456.70, quantity: 150, orders: 12 },
        { price: 2456.65, quantity: 200, orders: 8 },
        { price: 2456.60, quantity: 175, orders: 15 },
        { price: 2456.55, quantity: 300, orders: 20 },
        { price: 2456.50, quantity: 250, orders: 18 }
      ],
      asks: [
        { price: 2456.80, quantity: 180, orders: 14 },
        { price: 2456.85, quantity: 220, orders: 16 },
        { price: 2456.90, quantity: 195, orders: 11 },
        { price: 2456.95, quantity: 280, orders: 22 },
        { price: 2457.00, quantity: 320, orders: 25 }
      ]
    });
    
    return () => {
      clearInterval(interval);
    };
  }, [fetchSmartMarketData]);

  // Advanced Order Functions (Performance Optimized with useCallback)
  const addOrderLeg = useCallback((leg: Partial<OrderLeg>) => {
    const newLeg: OrderLeg = {
      id: `leg_${Date.now()}`,
      instrument: leg.instrument || 'CE',
      symbol: leg.symbol || selectedSymbol,
      strike: leg.strike,
      expiry: leg.expiry || selectedExpiry,
      action: leg.action || 'BUY',
      quantity: leg.quantity || 50,
      price: leg.price || 0,
      orderType: leg.orderType || 'LIMIT'
    };
    
    setCurrentOrder(prev => ({
      ...prev,
      legs: [...prev.legs, newLeg]
    }));
  }, [selectedSymbol, selectedExpiry]);

  const removeOrderLeg = useCallback((legId: string) => {
    setCurrentOrder(prev => ({
      ...prev,
      legs: prev.legs.filter(leg => leg.id !== legId)
    }));
  }, []);

  const updateOrderLeg = useCallback((legId: string, updates: Partial<OrderLeg>) => {
    setCurrentOrder(prev => ({
      ...prev,
      legs: prev.legs.map(leg => 
        leg.id === legId ? { ...leg, ...updates } : leg
      )
    }));
  }, []);

  // Memoized calculations for performance
  const orderAnalysis = useMemo(() => {
    if (currentOrder.legs.length === 0) return null;
    
    const totalCredit = currentOrder.legs.reduce((sum, leg) => {
      return sum + (leg.action === 'SELL' ? leg.price : -leg.price) * leg.quantity;
    }, 0);
    
    const maxRisk = Math.abs(totalCredit) + currentOrder.legs.reduce((risk, leg) => {
      if (leg.instrument !== 'EQUITY' && leg.strike) {
        return risk + Math.abs(leg.quantity * leg.strike);
      }
      return risk;
    }, 0);
    
    return {
      netCredit: totalCredit,
      maxRisk: maxRisk,
      maxProfit: totalCredit > 0 ? totalCredit : maxRisk,
      breakEven: [24000] // Simplified calculation
    };
  }, [currentOrder.legs]);

  const predefinedStrategies = useMemo(() => [
    {
      name: 'Long Straddle',
      description: 'Buy Call + Buy Put (same strike)',
      legs: [
        { instrument: 'CE' as const, action: 'BUY' as const, strike: 24000 },
        { instrument: 'PE' as const, action: 'BUY' as const, strike: 24000 }
      ]
    },
    {
      name: 'Short Strangle',
      description: 'Sell OTM Call + Sell OTM Put',
      legs: [
        { instrument: 'CE' as const, action: 'SELL' as const, strike: 24100 },
        { instrument: 'PE' as const, action: 'SELL' as const, strike: 23900 }
      ]
    },
    {
      name: 'Bull Call Spread',
      description: 'Buy ITM Call + Sell OTM Call',
      legs: [
        { instrument: 'CE' as const, action: 'BUY' as const, strike: 23950 },
        { instrument: 'CE' as const, action: 'SELL' as const, strike: 24050 }
      ]
    }
  ], []);

  // Create predefined strategy
  const createPredefinedStrategy = useCallback((strategyTemplate: any) => {
    const legs = strategyTemplate.legs.map((legTemplate: any, index: number) => {
      // Get market price for the symbol if available
      const symbolData = marketData.find(data => data.symbol === selectedSymbol);
      const basePrice = symbolData?.ltp || 24000; // Use LTP or fallback to reasonable default
      
      // Calculate option price based on strike and underlying price
      const priceDiff = Math.abs((legTemplate.strike || basePrice) - basePrice);
      const estimatedPrice = Math.max(0.5, 50 - (priceDiff / 100)); // Simple option pricing estimate
      
      return {
        id: `leg_${Date.now()}_${index}`,
        instrument: legTemplate.instrument,
        symbol: selectedSymbol,
        strike: legTemplate.strike,
        expiry: selectedExpiry,
        action: legTemplate.action,
        quantity: 50,
        price: estimatedPrice, // Use estimated price based on market data
        orderType: 'LIMIT' as const
      };
    });
    
    setCurrentOrder({
      id: `order_${Date.now()}`,
      name: strategyTemplate.name,
      strategy: 'CUSTOM',
      legs,
      netCredit: 0,
      maxRisk: 0,
      maxProfit: 0,
      breakEven: []
    });
  }, [selectedSymbol, selectedExpiry, marketData]);

  useEffect(() => {
    // Initialize real-time connection if enabled
    if (useRealTimeData) {
      const initializeRealTimeConnection = async () => {
        try {
          await webSocketService.connect();
          // Subscribe to market data for selected symbols
          const symbols = watchlistSymbols;
          symbols.forEach(symbol => {
            webSocketService.subscribe(`market_data_${symbol}`, (data: any) => {
              // Handle real-time market data updates
              console.log('Real-time market data:', data);
            });
          });
          console.log('Real-time data streaming enabled');
        } catch (error) {
          console.error('Failed to connect to real-time WebSocket:', error);
          // Fallback to historical data if real-time fails
          setUseRealTimeData(false);
        }
      };

      initializeRealTimeConnection();

      return () => {
        webSocketService.disconnect();
      };
    }

    // For non-real-time mode, use smart data service with periodic updates
    if (!useRealTimeData) {
      const interval = setInterval(() => {
        fetchSmartMarketData();
      }, 10000); // Update every 10 seconds when not real-time

      // Cleanup interval on unmount or when switching to real-time
      return () => {
        clearInterval(interval);
      };
    }
  }, [useRealTimeData, fetchSmartMarketData, watchlistSymbols]);

  const connectWebSocket = () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    try {
      wsRef.current = new WebSocket('ws://localhost:8000/ws/market-data');
      
      wsRef.current.onopen = () => {
        console.log('Connected to market data stream');
        setIsLive(true);
        
        // Subscribe to symbols
        watchlistSymbols.forEach(symbol => {
          wsRef.current?.send(JSON.stringify({
            action: 'subscribe',
            symbol: symbol
          }));
        });
      };

      wsRef.current.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        if (data.type === 'market_data') {
          setMarketData(prev => {
            const updated = [...prev];
            const index = updated.findIndex(item => item.symbol === data.symbol);
            if (index !== -1) {
              updated[index] = { ...updated[index], ...data };
            }
            return updated;
          });
        }
        
        if (data.type === 'depth' && data.symbol === selectedSymbol) {
          setOrderBook({
            bids: data.depth.buy || [],
            asks: data.depth.sell || []
          });
        }
      };

      wsRef.current.onclose = () => {
        console.log('Disconnected from market data stream');
        setIsLive(false);
      };

      wsRef.current.onerror = (error) => {
        console.error('WebSocket error:', error);
        setIsLive(false);
      };
    } catch (error) {
      console.error('Failed to connect to WebSocket:', error);
      setIsLive(false);
    }
  };

  const disconnectWebSocket = () => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
      setIsLive(false);
    }
  };

  const selectedMarketData = Array.isArray(marketData) && marketData.length > 0
    ? marketData.find(data => data.symbol === selectedSymbol) || marketData[0]
    : { 
        symbol: selectedSymbol, 
        ltp: 0, 
        change: 0, 
        changePercent: 0, 
        volume: 0, 
        high: 0, 
        low: 0, 
        open: 0, 
        close: 0 
      };

  const formatNumber = (num: number, type: 'price' | 'volume' | 'percent') => {
    if (type === 'price') return `₹${num.toFixed(2)}`;
    if (type === 'volume') {
      if (num >= 1000000) return `${(num / 1000000).toFixed(1)}M`;
      if (num >= 1000) return `${(num / 1000).toFixed(1)}K`;
      return num.toString();
    }
    if (type === 'percent') return `${num.toFixed(2)}%`;
    return num.toString();
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      {/* Header */}
      <div className="bg-gray-900 border-b border-gray-800 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-6">
            <h1 className="text-2xl font-bold">SimplAlgo Trading</h1>
            
            {/* Symbol Selector */}
            <select
              value={selectedSymbol}
              onChange={(e) => setSelectedSymbol(e.target.value)}
              className="bg-gray-800 text-white rounded px-4 py-2 border border-gray-700 focus:border-blue-500"
            >
              {watchlistSymbols.map(symbol => (
                <option key={symbol} value={symbol}>{symbol}</option>
              ))}
            </select>
            
            {/* Expiry Selector */}
            <select
              value={selectedExpiry}
              onChange={(e) => setSelectedExpiry(e.target.value)}
              className="bg-gray-800 text-white rounded px-4 py-2 border border-gray-700 focus:border-blue-500"
            >
              {expiryDates.map(date => (
                <option key={date} value={date}>{date}</option>
              ))}
            </select>
            
            {/* Timeframe Selector */}
            <select
              value={timeframe}
              onChange={(e) => setTimeframe(e.target.value as '1m' | '5m' | '15m' | '1h' | '1d')}
              className="bg-gray-800 text-white rounded px-4 py-2 border border-gray-700 focus:border-blue-500"
            >
              <option value="1m">1m</option>
              <option value="5m">5m</option>
              <option value="15m">15m</option>
              <option value="1h">1h</option>
              <option value="1d">1D</option>
            </select>
          </div>
          
          {/* Connection Status */}
          <div className="flex items-center space-x-4">
            {/* Real-time Data Toggle */}
            <button
              onClick={() => setUseRealTimeData(!useRealTimeData)}
              className={`px-3 py-2 rounded-lg font-medium transition-all flex items-center ${
                useRealTimeData 
                  ? 'bg-green-600 text-white' 
                  : 'bg-blue-600 text-white hover:bg-blue-700'
              }`}
            >
              <Activity className={`w-4 h-4 mr-2 ${useRealTimeData ? 'animate-pulse' : ''}`} />
              {useRealTimeData ? 'LIVE' : 'HISTORICAL'}
            </button>

            {/* Connection Status (enhanced for real-time) */}
            <div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-sm ${
              useRealTimeData && connectionStatus.status === 'connected'
                ? 'bg-green-900 text-green-300' 
                : useRealTimeData
                ? 'bg-red-900 text-red-300'
                : isLive ? 'bg-green-900 text-green-300' : 'bg-red-900 text-red-300'
            }`}>
              <Activity className={`w-4 h-4 ${
                (useRealTimeData && connectionStatus.status === 'connected') || isLive ? 'animate-pulse' : ''
              }`} />
              <span>
                {useRealTimeData 
                  ? (connectionStatus.status?.toUpperCase() || 'DISCONNECTED')
                  : (isLive ? 'LIVE' : 'OFFLINE')
                }
              </span>
            </div>
            
            {/* Advanced Orders Toggle */}
            <button
              onClick={() => setShowAdvancedOrders(!showAdvancedOrders)}
              className={`px-4 py-2 rounded-lg font-medium transition-all flex items-center ${
                showAdvancedOrders 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              <Calculator className="w-4 h-4 mr-2" />
              Advanced Orders
            </button>
            
            <button
              onClick={isLive ? disconnectWebSocket : connectWebSocket}
              className={`px-4 py-2 rounded font-medium transition-colors ${
                isLive 
                  ? 'bg-red-600 hover:bg-red-700 text-white'
                  : 'bg-green-600 hover:bg-green-700 text-white'
              }`}
            >
              {isLive ? 'Disconnect' : 'Connect'}
            </button>
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="bg-gray-900 border-b border-gray-800 px-6">
        <div className="flex space-x-1">
          {[
            { id: 'overview', label: 'Trading Overview', icon: <Activity className="h-4 w-4" /> },
            { id: 'orderflow', label: 'Order Flow DOM', icon: <BarChart3 className="h-4 w-4" /> },
            { id: 'chart', label: 'Charts', icon: <TrendingUp className="h-4 w-4" /> },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`flex items-center space-x-2 px-4 py-3 border-b-2 font-medium text-sm transition-colors ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-400'
                  : 'border-transparent text-gray-400 hover:text-white hover:border-gray-600'
              }`}
            >
              {tab.icon}
              <span>{tab.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Main Content */}
      <div className="p-6 space-y-6">
        {/* Trading Overview Tab */}
        {activeTab === 'overview' && (
          <>
            {/* Master Signal Dashboard - Top Priority */}
            <div className="grid grid-cols-1 lg:grid-cols-5 gap-4 mb-6">
              <div className="lg:col-span-2">
                <MasterSignalDashboard symbols={[selectedSymbol]} />
              </div>
              
              {/* Market Summary */}
              <div className="lg:col-span-3 grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-gray-900 rounded-xl p-4 border border-gray-800">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-gray-400 text-sm">LTP</span>
                    <div className={`flex items-center space-x-1 ${
                      selectedMarketData.change >= 0 ? 'text-green-400' : 'text-red-400'
                    }`}>
                      {selectedMarketData.change >= 0 ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                      <span className="text-sm">{formatNumber(selectedMarketData.changePercent, 'percent')}</span>
                    </div>
                  </div>
                  <div className="text-2xl font-bold">{formatNumber(selectedMarketData.ltp, 'price')}</div>
                  <div className={`text-sm ${selectedMarketData.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {selectedMarketData.change >= 0 ? '+' : ''}{formatNumber(selectedMarketData.change, 'price')}
                  </div>
                </div>
                
                <div className="bg-gray-900 rounded-xl p-4 border border-gray-800">
                  <div className="text-gray-400 text-sm mb-2">Volume</div>
                  <div className="text-xl font-bold">{formatNumber(selectedMarketData.volume, 'volume')}</div>
                  <div className="text-sm text-gray-400">shares</div>
                </div>
                
                <div className="bg-gray-900 rounded-xl p-4 border border-gray-800">
                  <div className="text-gray-400 text-sm mb-2">High / Low</div>
                  <div className="text-lg font-semibold text-green-400">{formatNumber(selectedMarketData.high, 'price')}</div>
                  <div className="text-lg font-semibold text-red-400">{formatNumber(selectedMarketData.low, 'price')}</div>
                </div>
              </div>
            </div>

        {/* Advanced Order Interface */}
        {showAdvancedOrders && (
          <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-bold">Advanced Multi-Leg Orders</h2>
              <div className="flex space-x-2">
                <select
                  value={currentOrder.strategy}
                  onChange={(e) => setCurrentOrder(prev => ({ ...prev, strategy: e.target.value as any }))}
                  className="bg-gray-800 text-white rounded px-3 py-2 border border-gray-700"
                >
                  <option value="CUSTOM">Custom Strategy</option>
                  <option value="STRADDLE">Straddle</option>
                  <option value="STRANGLE">Strangle</option>
                  <option value="SPREAD">Spread</option>
                  <option value="BUTTERFLY">Butterfly</option>
                </select>
                <button
                  onClick={() => addOrderLeg({})}
                  className="bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded flex items-center"
                >
                  <Plus className="w-4 h-4 mr-2" />
                  Add Leg
                </button>
              </div>
            </div>

            {/* Predefined Strategies */}
            <div className="mb-6">
              <h3 className="text-lg font-semibold mb-3">Quick Strategies</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {predefinedStrategies.map((strategy, index) => (
                  <div
                    key={index}
                    className="bg-gray-800 p-4 rounded-lg border border-gray-700 hover:border-blue-500 cursor-pointer transition-colors"
                    onClick={() => createPredefinedStrategy(strategy)}
                  >
                    <h4 className="font-semibold text-blue-400">{strategy.name}</h4>
                    <p className="text-sm text-gray-400 mt-1">{strategy.description}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Order Legs */}
            {currentOrder.legs.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-3">Order Legs</h3>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="bg-gray-800">
                        <th className="px-4 py-2 text-left">Instrument</th>
                        <th className="px-4 py-2 text-left">Strike</th>
                        <th className="px-4 py-2 text-left">Action</th>
                        <th className="px-4 py-2 text-left">Quantity</th>
                        <th className="px-4 py-2 text-left">Price</th>
                        <th className="px-4 py-2 text-left">Type</th>
                        <th className="px-4 py-2"></th>
                      </tr>
                    </thead>
                    <tbody>
                      {currentOrder.legs.map((leg) => (
                        <tr key={leg.id} className="border-t border-gray-700">
                          <td className="px-4 py-2">
                            <select
                              value={leg.instrument}
                              onChange={(e) => updateOrderLeg(leg.id, { instrument: e.target.value as any })}
                              className="bg-gray-800 text-white rounded px-2 py-1 text-sm"
                            >
                              <option value="CE">Call</option>
                              <option value="PE">Put</option>
                              <option value="EQUITY">Equity</option>
                            </select>
                          </td>
                          <td className="px-4 py-2">
                            <input
                              type="number"
                              value={leg.strike || ''}
                              onChange={(e) => updateOrderLeg(leg.id, { strike: Number(e.target.value) })}
                              className="bg-gray-800 text-white rounded px-2 py-1 text-sm w-20"
                              placeholder="Strike"
                            />
                          </td>
                          <td className="px-4 py-2">
                            <select
                              value={leg.action}
                              onChange={(e) => updateOrderLeg(leg.id, { action: e.target.value as any })}
                              className="bg-gray-800 text-white rounded px-2 py-1 text-sm"
                            >
                              <option value="BUY">Buy</option>
                              <option value="SELL">Sell</option>
                            </select>
                          </td>
                          <td className="px-4 py-2">
                            <input
                              type="number"
                              value={leg.quantity}
                              onChange={(e) => updateOrderLeg(leg.id, { quantity: Number(e.target.value) })}
                              className="bg-gray-800 text-white rounded px-2 py-1 text-sm w-16"
                            />
                          </td>
                          <td className="px-4 py-2">
                            <input
                              type="number"
                              step="0.05"
                              value={leg.price}
                              onChange={(e) => updateOrderLeg(leg.id, { price: Number(e.target.value) })}
                              className="bg-gray-800 text-white rounded px-2 py-1 text-sm w-20"
                            />
                          </td>
                          <td className="px-4 py-2">
                            <select
                              value={leg.orderType}
                              onChange={(e) => updateOrderLeg(leg.id, { orderType: e.target.value as any })}
                              className="bg-gray-800 text-white rounded px-2 py-1 text-sm"
                            >
                              <option value="LIMIT">Limit</option>
                              <option value="MARKET">Market</option>
                              <option value="SL">SL</option>
                              <option value="SL-M">SL-M</option>
                            </select>
                          </td>
                          <td className="px-4 py-2">
                            <button
                              onClick={() => removeOrderLeg(leg.id)}
                              className="text-red-400 hover:text-red-300"
                            >
                              <Minus className="w-4 h-4" />
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Order Analysis */}
            {orderAnalysis && (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                <div className="bg-gray-800 p-4 rounded-lg">
                  <div className="text-gray-400 text-sm">Net Credit/Debit</div>
                  <div className={`text-xl font-bold ${orderAnalysis.netCredit >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    ₹{orderAnalysis.netCredit.toFixed(2)}
                  </div>
                </div>
                <div className="bg-gray-800 p-4 rounded-lg">
                  <div className="text-gray-400 text-sm">Max Risk</div>
                  <div className="text-xl font-bold text-red-400">₹{orderAnalysis.maxRisk.toFixed(2)}</div>
                </div>
                <div className="bg-gray-800 p-4 rounded-lg">
                  <div className="text-gray-400 text-sm">Max Profit</div>
                  <div className="text-xl font-bold text-green-400">₹{orderAnalysis.maxProfit.toFixed(2)}</div>
                </div>
                <div className="bg-gray-800 p-4 rounded-lg">
                  <div className="text-gray-400 text-sm">Break Even</div>
                  <div className="text-xl font-bold text-blue-400">₹{orderAnalysis.breakEven[0]}</div>
                </div>
              </div>
            )}

            {/* Order Actions */}
            {currentOrder.legs.length > 0 && (
              <div className="flex justify-end space-x-4">
                <button
                  onClick={() => setCurrentOrder({ id: '', name: '', strategy: 'CUSTOM', legs: [], netCredit: 0, maxRisk: 0, maxProfit: 0, breakEven: [] })}
                  className="px-4 py-2 bg-gray-700 hover:bg-gray-600 rounded"
                >
                  Clear
                </button>
                <button
                  onClick={() => {
                    // TODO: Implement order preview
                    console.log('Preview order:', currentOrder);
                  }}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded flex items-center"
                >
                  <Eye className="w-4 h-4 mr-2" />
                  Preview
                </button>
                <button
                  onClick={() => {
                    // TODO: Implement order submission
                    console.log('Submit order:', currentOrder);
                  }}
                  className="px-4 py-2 bg-green-600 hover:bg-green-700 rounded flex items-center"
                >
                  <Zap className="w-4 h-4 mr-2" />
                  Submit Order
                </button>
              </div>
            )}
          </div>
        )}

        {/* Charts and Order Book Row */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Enhanced Trading Chart */}
          <div className="lg:col-span-3">
            {useRealTimeData ? (
              /* Real-time Professional Order Flow with streaming data */
              <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
                <div className="flex justify-between items-center mb-4">
                  <h3 className="text-lg font-semibold text-white">Professional Order Flow - {selectedSymbol}</h3>
                  <div className="flex items-center space-x-2">
                    <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                    <span className="text-green-400 text-sm font-medium">STREAMING</span>
                  </div>
                </div>
                <ProfessionalOrderFlow 
                  instrumentToken={getInstrumentToken(selectedSymbol)}
                  symbol={selectedSymbol}
                  height="calc(100vh - 200px)"
                  showVolumeProfile={true}
                  showTimeAndSales={true}
                />
              </div>
            ) : (selectedSymbol === 'NIFTY' || selectedSymbol === 'BANKNIFTY') ? (
              /* Static TradingView Chart for NIFTY/BANKNIFTY */
              <TradingViewChart
                symbol={selectedSymbol as 'NIFTY' | 'BANKNIFTY'}
                timeframe={timeframe}
                height={500}
              />
            ) : (
              /* Fallback for other symbols */
              <div className="bg-gray-900 rounded-xl p-6 border border-gray-800 h-[500px] flex items-center justify-center">
                <div className="text-center">
                  <BarChart3 className="w-16 h-16 text-gray-600 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold text-gray-400 mb-2">Chart Not Available</h3>
                  <p className="text-gray-500">
                    {useRealTimeData 
                      ? 'Enable real-time data for live charts on all symbols' 
                      : 'TradingView charts are available for NIFTY and BANKNIFTY only.'
                    }
                  </p>
                  <p className="text-gray-500 mt-2">Selected: {selectedSymbol}</p>
                  {!useRealTimeData && (
                    <button
                      onClick={() => setUseRealTimeData(true)}
                      className="mt-4 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                    >
                      Enable Real-time Charts
                    </button>
                  )}
                </div>
              </div>
            )}
          </div>
          
          {/* Order Book */}
          <div className="bg-gray-900 rounded-xl p-4 border border-gray-800">
            <h3 className="text-lg font-bold mb-4">Order Book</h3>
            
            <div className="space-y-2">
              {/* Asks */}
              <div>
                <div className="text-xs text-gray-400 mb-2">ASKS</div>
                {orderBook.asks.slice(0, 5).map((ask, index) => (
                  <div key={index} className="flex justify-between items-center text-sm py-1">
                    <span className="text-red-400">{formatNumber(ask.price, 'price')}</span>
                    <span className="text-gray-400">{ask.quantity}</span>
                  </div>
                ))}
              </div>
              
              {/* Spread */}
              <div className="border-t border-b border-gray-800 py-2 text-center">
                <div className="text-xs text-gray-400">Spread</div>
                <div className="text-sm font-bold">
                  {orderBook.asks.length > 0 && orderBook.bids.length > 0 
                    ? formatNumber(orderBook.asks[0].price - orderBook.bids[0].price, 'price')
                    : 'N/A'
                  }
                </div>
              </div>
              
              {/* Bids */}
              <div>
                <div className="text-xs text-gray-400 mb-2">BIDS</div>
                {orderBook.bids.slice(0, 5).map((bid, index) => (
                  <div key={index} className="flex justify-between items-center text-sm py-1">
                    <span className="text-green-400">{formatNumber(bid.price, 'price')}</span>
                    <span className="text-gray-400">{bid.quantity}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Watchlist */}
        <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
          <h3 className="text-xl font-bold mb-4">Watchlist</h3>
          
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-800">
                  <th className="text-left py-3 px-4 text-gray-400 font-medium">Symbol</th>
                  <th className="text-right py-3 px-4 text-gray-400 font-medium">LTP</th>
                  <th className="text-right py-3 px-4 text-gray-400 font-medium">Change</th>
                  <th className="text-right py-3 px-4 text-gray-400 font-medium">Volume</th>
                  <th className="text-right py-3 px-4 text-gray-400 font-medium">High</th>
                  <th className="text-right py-3 px-4 text-gray-400 font-medium">Low</th>
                </tr>
              </thead>
              <tbody>
                {(Array.isArray(marketData) && marketData.length > 0 ? marketData : []).map((data, index) => (
                  <tr 
                    key={data.symbol} 
                    className={`border-b border-gray-800/50 hover:bg-gray-800 cursor-pointer ${
                      data.symbol === selectedSymbol ? 'bg-gray-800' : ''
                    }`}
                    onClick={() => setSelectedSymbol(data.symbol)}
                  >
                    <td className="py-3 px-4 font-medium text-white">{data.symbol}</td>
                    <td className="py-3 px-4 text-right text-white">{formatNumber(data.ltp, 'price')}</td>
                    <td className={`py-3 px-4 text-right ${data.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                      <div className="flex items-center justify-end space-x-1">
                        {data.change >= 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                        <span>{formatNumber(data.changePercent, 'percent')}</span>
                      </div>
                    </td>
                    <td className="py-3 px-4 text-right text-gray-400">{formatNumber(data.volume, 'volume')}</td>
                    <td className="py-3 px-4 text-right text-green-400">{formatNumber(data.high, 'price')}</td>
                    <td className="py-3 px-4 text-right text-red-400">{formatNumber(data.low, 'price')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
          </>
        )}

        {/* Order Flow DOM Tab */}
        {activeTab === 'orderflow' && (
          <AdvancedOrderFlow 
            instrumentToken={selectedSymbol === 'NIFTY' ? 256265 : 260105}
            symbol={selectedSymbol}
            maxLevels={20}
            enableVolumeProfile={true}
            enableTimeAndSales={true}
          />
        )}

        {/* Charts Tab */}
        {activeTab === 'chart' && (
          <div className="space-y-6">
            <div className="bg-gray-900 rounded-xl p-6 border border-gray-800">
              <h2 className="text-xl font-bold mb-4">Professional Order Flow</h2>
              <ProfessionalOrderFlow 
                instrumentToken={getInstrumentToken("NIFTY")}
                symbol="NIFTY"
                height="calc(100vh - 250px)"
                showVolumeProfile={true}
                showTimeAndSales={true}
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default TradingDashboard;
