import React from 'react';
import { TrendingUp, TrendingDown } from 'lucide-react';

interface IndexPricesProps {
  marketData: any;
}

const IndexPrices: React.FC<IndexPricesProps> = ({ marketData }) => {
  const niftyData = marketData?.NIFTY || { price: 0, change: 0, volume: 0 };
  const bankniftyData = marketData?.BANKNIFTY || { price: 0, change: 0, volume: 0 };

  const formatPrice = (price: number) => price.toFixed(2);
  const formatChange = (change: number) => (change >= 0 ? '+' : '') + change.toFixed(2) + '%';
  const formatVolume = (volume: number) => (volume / 1000000).toFixed(2) + 'M';

  return (
    <div className="bg-gray-800 rounded-lg p-6">
      <h2 className="text-xl font-semibold mb-4 text-white">Index Prices</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* NIFTY */}
        <div className="bg-gray-700 rounded-lg p-4">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-lg font-semibold text-white">NIFTY</h3>
            {niftyData.change >= 0 ? (
              <TrendingUp className="w-5 h-5 text-green-400" />
            ) : (
              <TrendingDown className="w-5 h-5 text-red-400" />
            )}
          </div>
          <div className="space-y-1">
            <div className="text-2xl font-bold text-white">
              ₹{formatPrice(niftyData.price)}
            </div>
            <div className={`text-sm ${niftyData.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              {formatChange(niftyData.change)}
            </div>
            <div className="text-xs text-gray-400">
              Volume: {formatVolume(niftyData.volume)}
            </div>
          </div>
        </div>

        {/* BANKNIFTY */}
        <div className="bg-gray-700 rounded-lg p-4">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-lg font-semibold text-white">BANKNIFTY</h3>
            {bankniftyData.change >= 0 ? (
              <TrendingUp className="w-5 h-5 text-green-400" />
            ) : (
              <TrendingDown className="w-5 h-5 text-red-400" />
            )}
          </div>
          <div className="space-y-1">
            <div className="text-2xl font-bold text-white">
              ₹{formatPrice(bankniftyData.price)}
            </div>
            <div className={`text-sm ${bankniftyData.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              {formatChange(bankniftyData.change)}
            </div>
            <div className="text-xs text-gray-400">
              Volume: {formatVolume(bankniftyData.volume)}
            </div>
          </div>
        </div>
      </div>

      {/* Market Status */}
      <div className="mt-4 flex items-center justify-between text-sm">
        <span className="text-gray-400">Last Updated: {new Date().toLocaleTimeString()}</span>
        <span className="bg-green-600 text-white px-2 py-1 rounded text-xs">
          Market Open
        </span>
      </div>
    </div>
  );
};

export default IndexPrices;
