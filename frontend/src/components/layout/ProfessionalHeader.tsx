import React, { useState, useEffect } from 'react';
import {
  Search,
  Bell,
  Settings,
  User,
  Maximize2,
  Minimize2,
  Wifi,
  WifiOff,
  TrendingUp,
  TrendingDown,
  Activity,
  DollarSign,
  AlertCircle,
  CheckCircle
} from 'lucide-react';
import { useTokenManager } from '../token/useTokenManager';
import { webSocketService } from '../../services/api/enhanced_websocket';
import { useAppSelector } from '../../store/hooks';

interface MarketData {
  symbol: string;
  price: number;
  change: number;
  changePercent: number;
  volume?: number;
  timestamp?: string;
}

interface PortfolioData {
  totalValue: number;
  dayPnL: number;
  dayPnLPercent: number;
  availableMargin: number;
  usedMargin: number;
  utilization: number;
}

interface HeaderProps {
  isFullscreen: boolean;
  onToggleFullscreen: () => void;
  connectionStatus: 'connected' | 'disconnected' | 'connecting' | 'reconnecting' | 'failed';
}

const ProfessionalHeader: React.FC<HeaderProps> = ({
  isFullscreen,
  onToggleFullscreen,
  connectionStatus
}) => {
  const [currentTime, setCurrentTime] = useState(new Date());
  const [marketData, setMarketData] = useState<MarketData[]>([
    { symbol: 'NIFTY', price: 19876.50, change: 168.25, changePercent: 0.85 },
    { symbol: 'BANKNIFTY', price: 44521.75, change: -89.50, changePercent: -0.20 },
    { symbol: 'SENSEX', price: 66589.93, change: 245.32, changePercent: 0.37 }
  ]);
  const [portfolioData, setPortfolioData] = useState<PortfolioData>({
    totalValue: 1000000,
    dayPnL: 4743.75,
    dayPnLPercent: 0.47,
    availableMargin: 75000,
    usedMargin: 125000,
    utilization: 62.5
  });
  const [notifications] = useState(3);
  const [searchQuery, setSearchQuery] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const { tokenStatus } = useTokenManager();

  // Get streaming connection status from Redux store
  const streamingConnection = useAppSelector(state => state.streaming?.connection);

  // Initialize WebSocket connection and subscribe to market data
  useEffect(() => {
    const initializeStreaming = async () => {
      try {
        // Test connection first
        const canConnect = await webSocketService.testConnection();
        if (!canConnect) {
          console.error('❌ WebSocket test connection failed');
          setIsStreaming(false);
          return;
        }

        // Connect to WebSocket (singleton service handles multiple calls)
        await webSocketService.connect();
        setIsStreaming(true);

        // Subscribe to market data for watchlist symbols
        const symbols = ['NIFTY', 'BANKNIFTY', 'SENSEX'];
        symbols.forEach(symbol => {
          webSocketService.subscribe(`market_data_${symbol}`, (data: any) => {
            setMarketData(prev => {
              const updated = prev.map(item => {
                if (item.symbol === symbol) {
                  return {
                    ...item,
                    price: data.ltp || item.price,
                    change: data.change || item.change,
                    changePercent: data.change_percent || item.changePercent,
                    volume: data.volume,
                    timestamp: data.timestamp
                  };
                }
                return item;
              });
              return updated;
            });
          });
        });

        // Subscribe to portfolio updates
        webSocketService.subscribe('portfolio_updates', (data: any) => {
          setPortfolioData(prev => ({
            totalValue: data.total_value || prev.totalValue,
            dayPnL: data.day_pnl || prev.dayPnL,
            dayPnLPercent: data.day_pnl_percent || prev.dayPnLPercent,
            availableMargin: data.available_margin || prev.availableMargin,
            usedMargin: data.used_margin || prev.usedMargin,
            utilization: data.utilization || prev.utilization
          }));
        });

        console.log('📡 Header streaming initialized');
      } catch (error) {
        console.error('❌ Failed to initialize header streaming:', error);
        setIsStreaming(false);
      }
    };

    initializeStreaming();

    // Cleanup on unmount - Don't disconnect, just unsubscribe
    return () => {
      // Don't call disconnect() as other components might be using the connection
      setIsStreaming(false);
    };
  }, []);

  // Update time every second
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  // Fallback data refresh when not streaming
  useEffect(() => {
    if (!isStreaming) {
      const fallbackRefresh = setInterval(() => {
        // Simulate small price movements when not connected to real data
        setMarketData(prev => prev.map(item => ({
          ...item,
          price: item.price + (Math.random() - 0.5) * 10,
          change: item.change + (Math.random() - 0.5) * 5,
          changePercent: item.changePercent + (Math.random() - 0.5) * 0.1
        })));
      }, 5000);

      return () => clearInterval(fallbackRefresh);
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isStreaming]);

  const getConnectionIcon = () => {
    // Use actual streaming connection status when available
    const actualStatus = streamingConnection?.status || connectionStatus;
    
    switch (actualStatus) {
      case 'connected':
        return <Wifi size={16} className="text-green-500" />;
      case 'disconnected':
        return <WifiOff size={16} className="text-red-500" />;
      case 'connecting':
      case 'reconnecting':
        return <Activity size={16} className="text-yellow-500 animate-pulse" />;
      default:
        return <WifiOff size={16} className="text-gray-500" />;
    }
  };

  const getConnectionText = () => {
    const actualStatus = streamingConnection?.status || connectionStatus;
    
    switch (actualStatus) {
      case 'connected':
        return isStreaming ? 'Streaming' : 'Connected';
      case 'disconnected':
        return 'Disconnected';
      case 'connecting':
        return 'Connecting...';
      case 'reconnecting':
        return 'Reconnecting...';
      default:
        return 'Unknown';
    }
  };

  return (
    <header className="bg-gray-900 border-b border-gray-800 px-6 py-3">
      <div className="flex items-center justify-between">
        {/* Left Section - Market Data Ticker */}
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-4">
            {marketData.map((data) => (
              <div key={data.symbol} className="flex items-center space-x-2">
                <span className="text-sm font-medium text-gray-300">{data.symbol}</span>
                <span className="text-sm font-semibold text-white">
                  ₹{data.price.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </span>
                <div className={`flex items-center space-x-1 ${
                  data.change >= 0 ? 'text-green-500' : 'text-red-500'
                }`}>
                  {data.change >= 0 ? (
                    <TrendingUp size={12} />
                  ) : (
                    <TrendingDown size={12} />
                  )}
                  <span className="text-xs font-medium">
                    {data.change >= 0 ? '+' : ''}{data.change.toFixed(2)} ({data.changePercent.toFixed(2)}%)
                  </span>
                </div>
                {data.timestamp && (
                  <span className="text-xs text-gray-500">
                    {new Date(data.timestamp).toLocaleTimeString('en-IN', { 
                      hour12: false, hour: '2-digit', minute: '2-digit' 
                    })}
                  </span>
                )}
              </div>
            ))}
            {isStreaming && (
              <div className="flex items-center space-x-1 text-green-400">
                <Activity size={12} className="animate-pulse" />
                <span className="text-xs font-medium">LIVE</span>
              </div>
            )}
          </div>
        </div>

        {/* Center Section - Search */}
        <div className="flex-1 max-w-md mx-8">
          <div className="relative">
            <Search size={20} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Search instruments, strategies, or commands..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
        </div>

        {/* Right Section - Controls & Status */}
        <div className="flex items-center space-x-4">
          {/* Time & Market Status */}
          <div className="text-right">
            <div className="text-sm font-medium text-white">
              {currentTime.toLocaleTimeString('en-IN', { 
                hour12: false,
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit'
              })}
            </div>
            <div className="text-xs text-gray-400">
              Market Open
            </div>
          </div>

          {/* Connection Status */}
          <div className="flex items-center space-x-2 px-3 py-1 rounded-lg bg-gray-800">
            {getConnectionIcon()}
            <span className="text-xs text-gray-300">{getConnectionText()}</span>
          </div>

          {/* Token Status */}
          <div className={`flex items-center space-x-2 px-3 py-1 rounded-lg ${
            tokenStatus.isValid ? 'bg-gray-800' : 'bg-red-900 bg-opacity-30 border border-red-500 border-opacity-30'
          }`}>
            {tokenStatus.isValid ? (
              <CheckCircle size={16} className="text-green-500" />
            ) : tokenStatus.status === 'checking' ? (
              <Activity size={16} className="text-yellow-500 animate-pulse" />
            ) : (
              <AlertCircle size={16} className="text-red-500" />
            )}
            <span className={`text-xs ${
              tokenStatus.isValid ? 'text-gray-300' : 'text-red-300'
            }`}>
              {tokenStatus.isValid ? 'Token OK' : 
               tokenStatus.status === 'checking' ? 'Checking...' : 'Token Issue'}
            </span>
          </div>

          {/* Portfolio Summary */}
          <div className="flex items-center space-x-3 px-3 py-1 rounded-lg bg-gray-800">
            <DollarSign size={16} className={portfolioData.dayPnL >= 0 ? "text-green-500" : "text-red-500"} />
            <div className="text-right">
              <div className={`text-sm font-semibold ${portfolioData.dayPnL >= 0 ? "text-green-500" : "text-red-500"}`}>
                {portfolioData.dayPnL >= 0 ? '+' : ''}₹{portfolioData.dayPnL.toLocaleString('en-IN', { 
                  minimumFractionDigits: 2, maximumFractionDigits: 2 
                })}
              </div>
              <div className="text-xs text-gray-400">
                Today's P&L ({portfolioData.dayPnLPercent.toFixed(2)}%)
              </div>
            </div>
          </div>

          {/* Notifications */}
          <button className="relative p-2 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors">
            <Bell size={18} className="text-gray-400 hover:text-white" />
            {notifications > 0 && (
              <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center font-medium">
                {notifications}
              </span>
            )}
          </button>

          {/* Settings */}
          <button className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors">
            <Settings size={18} className="text-gray-400 hover:text-white" />
          </button>

          {/* Fullscreen Toggle */}
          <button
            onClick={onToggleFullscreen}
            className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 transition-colors"
          >
            {isFullscreen ? (
              <Minimize2 size={18} className="text-gray-400 hover:text-white" />
            ) : (
              <Maximize2 size={18} className="text-gray-400 hover:text-white" />
            )}
          </button>

          {/* User Profile */}
          <div className="flex items-center space-x-2 pl-3 border-l border-gray-700">
            <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
              <User size={16} className="text-white" />
            </div>
            <div className="text-right">
              <div className="text-sm font-medium text-white">PNB304</div>
              <div className="text-xs text-gray-400">Zerodha</div>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Actions Bar */}
      <div className="mt-3 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <button className="px-3 py-1 text-xs bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-colors">
            Quick Buy
          </button>
          <button className="px-3 py-1 text-xs bg-red-600 hover:bg-red-700 text-white rounded-lg font-medium transition-colors">
            Quick Sell
          </button>
          <button className="px-3 py-1 text-xs bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors">
            Square Off All
          </button>
        </div>

        <div className="flex items-center space-x-4 text-xs text-gray-400">
          <span>Available: ₹{portfolioData.availableMargin.toLocaleString('en-IN')}</span>
          <span>Used: ₹{portfolioData.usedMargin.toLocaleString('en-IN')}</span>
          <span className={`${portfolioData.utilization > 80 ? 'text-red-400' : portfolioData.utilization > 60 ? 'text-yellow-400' : 'text-gray-400'}`}>
            Utilization: {portfolioData.utilization.toFixed(1)}%
          </span>
          {isStreaming && (
            <span className="text-green-400">● Live Data</span>
          )}
        </div>
      </div>
    </header>
  );
};

export default ProfessionalHeader;
