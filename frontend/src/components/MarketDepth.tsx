import React, { useState, useEffect } from 'react';
import { TrendingUp, TrendingDown, Activity, Volume2 } from 'lucide-react';

interface DepthLevel {
  price: number;
  quantity: number;
  orders: number;
}

interface MarketDepthData {
  symbol: string;
  ltp: number;
  change: number;
  changePercent: number;
  volume: number;
  avgPrice: number;
  buy: DepthLevel[];
  sell: DepthLevel[];
}

const MarketDepth: React.FC = () => {
  const [selectedSymbol, setSelectedSymbol] = useState('NIFTY50');
  const [depthData, setDepthData] = useState<MarketDepthData | null>(null);

  // Mock data for demonstration
  useEffect(() => {
    const mockData: MarketDepthData = {
      symbol: selectedSymbol,
      ltp: 24456.75,
      change: 125.80,
      changePercent: 0.52,
      volume: 145632,
      avgPrice: 24432.45,
      buy: [
        { price: 24456.50, quantity: 1250, orders: 8 },
        { price: 24456.25, quantity: 2100, orders: 12 },
        { price: 24456.00, quantity: 1850, orders: 15 },
        { price: 24455.75, quantity: 3200, orders: 22 },
        { price: 24455.50, quantity: 2750, orders: 18 },
      ],
      sell: [
        { price: 24457.00, quantity: 1100, orders: 6 },
        { price: 24457.25, quantity: 1950, orders: 11 },
        { price: 24457.50, quantity: 2400, orders: 16 },
        { price: 24457.75, quantity: 1600, orders: 9 },
        { price: 24458.00, quantity: 2800, orders: 20 },
      ]
    };
    setDepthData(mockData);
  }, [selectedSymbol]);

  if (!depthData) return <div>Loading...</div>;

  const maxQuantity = Math.max(
    ...depthData.buy.map(level => level.quantity),
    ...depthData.sell.map(level => level.quantity)
  );

  return (
    <div className="bg-gray-900 text-white min-h-screen p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-3xl font-bold">Market Depth</h1>
          
          {/* Symbol Selector */}
          <div className="flex space-x-2">
            {['NIFTY50', 'BANKNIFTY', 'FINNIFTY'].map((symbol) => (
              <button
                key={symbol}
                onClick={() => setSelectedSymbol(symbol)}
                className={`px-4 py-2 rounded-lg font-semibold transition-colors ${
                  selectedSymbol === symbol
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                }`}
              >
                {symbol}
              </button>
            ))}
          </div>
        </div>

        {/* Current Price Section */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Activity className="w-5 h-5 text-blue-400" />
              <span className="text-gray-400 text-sm">Last Price</span>
            </div>
            <div className="text-2xl font-bold">₹{depthData.ltp.toFixed(2)}</div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              {depthData.change >= 0 ? (
                <TrendingUp className="w-5 h-5 text-green-400" />
              ) : (
                <TrendingDown className="w-5 h-5 text-red-400" />
              )}
              <span className="text-gray-400 text-sm">Change</span>
            </div>
            <div className={`text-xl font-bold ${depthData.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              {depthData.change >= 0 ? '+' : ''}₹{depthData.change.toFixed(2)}
              <span className="text-sm ml-2">
                ({depthData.changePercent.toFixed(2)}%)
              </span>
            </div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Volume2 className="w-5 h-5 text-purple-400" />
              <span className="text-gray-400 text-sm">Volume</span>
            </div>
            <div className="text-xl font-bold">{depthData.volume.toLocaleString()}</div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Activity className="w-5 h-5 text-orange-400" />
              <span className="text-gray-400 text-sm">Avg Price</span>
            </div>
            <div className="text-xl font-bold">₹{depthData.avgPrice.toFixed(2)}</div>
          </div>
        </div>

        {/* Market Depth Table */}
        <div className="bg-gray-800 rounded-lg overflow-hidden">
          <div className="bg-gray-700 px-6 py-4 border-b border-gray-600">
            <h2 className="text-xl font-semibold">Order Book - {depthData.symbol}</h2>
          </div>
          
          <div className="grid grid-cols-2 gap-px bg-gray-600">
            {/* Buy Orders */}
            <div className="bg-gray-800">
              <div className="bg-green-900 px-4 py-3 text-center">
                <h3 className="font-semibold text-green-400">BUY ORDERS</h3>
              </div>
              
              <div className="px-4 py-2 bg-gray-700 text-xs font-semibold uppercase tracking-wide text-gray-400">
                <div className="grid grid-cols-4 gap-2">
                  <span>Price</span>
                  <span>Qty</span>
                  <span>Orders</span>
                  <span>Volume</span>
                </div>
              </div>
              
              {depthData.buy.map((level, index) => (
                <div key={index} className="px-4 py-2 border-b border-gray-700 hover:bg-gray-750 relative">
                  {/* Volume Bar */}
                  <div 
                    className="absolute left-0 top-0 h-full bg-green-900 opacity-20"
                    style={{ width: `${(level.quantity / maxQuantity) * 100}%` }}
                  />
                  
                  <div className="grid grid-cols-4 gap-2 relative z-10">
                    <span className="font-mono text-green-400 font-semibold">
                      {level.price.toFixed(2)}
                    </span>
                    <span className="font-mono">{level.quantity.toLocaleString()}</span>
                    <span className="text-gray-400">{level.orders}</span>
                    <span className="text-sm text-gray-400">
                      {(level.price * level.quantity / 100000).toFixed(1)}L
                    </span>
                  </div>
                </div>
              ))}
            </div>

            {/* Sell Orders */}
            <div className="bg-gray-800">
              <div className="bg-red-900 px-4 py-3 text-center">
                <h3 className="font-semibold text-red-400">SELL ORDERS</h3>
              </div>
              
              <div className="px-4 py-2 bg-gray-700 text-xs font-semibold uppercase tracking-wide text-gray-400">
                <div className="grid grid-cols-4 gap-2">
                  <span>Price</span>
                  <span>Qty</span>
                  <span>Orders</span>
                  <span>Volume</span>
                </div>
              </div>
              
              {depthData.sell.map((level, index) => (
                <div key={index} className="px-4 py-2 border-b border-gray-700 hover:bg-gray-750 relative">
                  {/* Volume Bar */}
                  <div 
                    className="absolute left-0 top-0 h-full bg-red-900 opacity-20"
                    style={{ width: `${(level.quantity / maxQuantity) * 100}%` }}
                  />
                  
                  <div className="grid grid-cols-4 gap-2 relative z-10">
                    <span className="font-mono text-red-400 font-semibold">
                      {level.price.toFixed(2)}
                    </span>
                    <span className="font-mono">{level.quantity.toLocaleString()}</span>
                    <span className="text-gray-400">{level.orders}</span>
                    <span className="text-sm text-gray-400">
                      {(level.price * level.quantity / 100000).toFixed(1)}L
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Summary Stats */}
        <div className="grid grid-cols-2 gap-4 mt-6">
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="text-lg font-semibold mb-3 text-green-400">Buy Side Summary</h3>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-gray-400">Total Quantity:</span>
                <span className="font-mono">
                  {depthData.buy.reduce((sum, level) => sum + level.quantity, 0).toLocaleString()}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Total Orders:</span>
                <span className="font-mono">
                  {depthData.buy.reduce((sum, level) => sum + level.orders, 0)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Avg Price:</span>
                <span className="font-mono text-green-400">
                  ₹{(depthData.buy.reduce((sum, level) => sum + level.price, 0) / depthData.buy.length).toFixed(2)}
                </span>
              </div>
            </div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <h3 className="text-lg font-semibold mb-3 text-red-400">Sell Side Summary</h3>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-gray-400">Total Quantity:</span>
                <span className="font-mono">
                  {depthData.sell.reduce((sum, level) => sum + level.quantity, 0).toLocaleString()}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Total Orders:</span>
                <span className="font-mono">
                  {depthData.sell.reduce((sum, level) => sum + level.orders, 0)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Avg Price:</span>
                <span className="font-mono text-red-400">
                  ₹{(depthData.sell.reduce((sum, level) => sum + level.price, 0) / depthData.sell.length).toFixed(2)}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MarketDepth;
