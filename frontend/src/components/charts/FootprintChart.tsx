/**
 * Enhanced Footprint Heatmap Component
 * Sierra Chart-style stacked heatmap visualization with bid/ask volume analysis
 * Shows price levels with color-coded volume intensity like traditional footprint charts
 */

import React, { useRef, useState, useCallback, useMemo } from 'react';
import { BarChart3 } from 'lucide-react';

interface FootprintData {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  // Footprint-specific data
  priceVolumes: Array<{
    price: number;
    buyVolume: number;
    sellVolume: number;
    totalVolume: number;
    imbalance: number;
  }>;
}

interface FootprintChartProps {
  symbol: string;
  height?: number | string;
  data: FootprintData[];
  tickSize?: number;
}

export const FootprintChart: React.FC<FootprintChartProps> = ({
  symbol,
  height = 600,
  data,
  tickSize = 0.05
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const [hoveredCell, setHoveredCell] = useState<{
    time: number;
    price: number;
    data: any;
  } | null>(null);

  // Format volume for display
  const formatVolume = useCallback((volume: number): string => {
    if (volume >= 1000000) return (volume / 1000000).toFixed(1) + 'M';
    if (volume >= 1000) return (volume / 1000).toFixed(1) + 'K';
    return volume.toString();
  }, []);

  // Get color intensity based on volume
  const getVolumeIntensity = useCallback((volume: number, maxVolume: number): number => {
    if (maxVolume === 0) return 0;
    return Math.min(volume / maxVolume, 1);
  }, []);

  // Get heatmap color for buy/sell volumes
  const getHeatmapColor = useCallback((buyVol: number, sellVol: number, maxVolume: number): string => {
    const totalVol = buyVol + sellVol;
    if (totalVol === 0) return 'rgba(55, 65, 81, 0.3)'; // gray-700 with opacity
    
    const intensity = getVolumeIntensity(totalVol, maxVolume);
    const buyRatio = buyVol / totalVol;
    
    if (buyRatio > 0.6) {
      // More buying - green shades
      return `rgba(34, 197, 94, ${0.3 + intensity * 0.7})`;
    } else if (buyRatio < 0.4) {
      // More selling - red shades
      return `rgba(239, 68, 68, ${0.3 + intensity * 0.7})`;
    } else {
      // Balanced - blue/gray shades
      return `rgba(59, 130, 246, ${0.3 + intensity * 0.5})`;
    }
  }, [getVolumeIntensity]);

  // Process data to create price level matrix
  const processedData = useMemo(() => {
    if (!data.length) return { matrix: [], priceRange: [], timeRange: [], maxVolume: 0 };

    // Get all unique prices and times
    const allPrices = new Set<number>();
    const allTimes = data.map(d => d.time).sort((a, b) => a - b);
    let maxVolume = 0;

    // Extract all price levels from all bars
    data.forEach(bar => {
      bar.priceVolumes.forEach(pv => {
        allPrices.add(Math.round(pv.price / tickSize) * tickSize);
        maxVolume = Math.max(maxVolume, pv.totalVolume);
      });
    });

    const sortedPrices = Array.from(allPrices).sort((a, b) => b - a); // Highest price first

    // Create matrix: [time][price] = {buyVol, sellVol, totalVol, imbalance}
    const matrix: { [time: number]: { [price: number]: any } } = {};
    
    data.forEach(bar => {
      matrix[bar.time] = {};
      
      // Initialize all prices for this time with zero volumes
      sortedPrices.forEach(price => {
        matrix[bar.time][price] = {
          buyVolume: 0,
          sellVolume: 0,
          totalVolume: 0,
          imbalance: 0
        };
      });

      // Fill in actual data
      bar.priceVolumes.forEach(pv => {
        const price = Math.round(pv.price / tickSize) * tickSize;
        if (matrix[bar.time][price]) {
          matrix[bar.time][price] = {
            buyVolume: pv.buyVolume,
            sellVolume: pv.sellVolume,
            totalVolume: pv.totalVolume,
            imbalance: pv.imbalance
          };
        }
      });
    });

    return {
      matrix,
      priceRange: sortedPrices,
      timeRange: allTimes,
      maxVolume
    };
  }, [data, tickSize]);

  const { matrix, priceRange, timeRange, maxVolume } = processedData;

  // Handle cell hover
  const handleCellHover = useCallback((time: number, price: number, cellData: any) => {
    setHoveredCell({ time, price, data: cellData });
  }, []);

  const handleCellLeave = useCallback(() => {
    setHoveredCell(null);
  }, []);

  if (!data.length) {
    return (
      <div 
        className="flex items-center justify-center bg-gray-900 border border-gray-700 rounded-lg"
        style={{ height: typeof height === 'string' ? height : `${height}px` }}
      >
        <div className="text-center text-gray-400">
          <BarChart3 className="w-12 h-12 mx-auto mb-4 opacity-50" />
          <p>No footprint data available</p>
        </div>
      </div>
    );
  }

  return (
    <div 
      ref={containerRef}
      className="relative bg-gray-900 border border-gray-700 rounded-lg overflow-hidden"
      style={{ height: typeof height === 'string' ? height : `${height}px` }}
    >
      {/* Header */}
      <div className="bg-gray-800 border-b border-gray-700 p-3 flex justify-between items-center">
        <div className="flex items-center space-x-4">
          <h3 className="text-white font-bold text-lg">{symbol} Footprint Heatmap</h3>
          <div className="text-xs text-gray-400 bg-gray-700 px-2 py-1 rounded">
            HEATMAP - Volume Analysis
          </div>
        </div>
        
        <div className="flex items-center space-x-4 text-xs text-gray-400">
          <span className="flex items-center space-x-1">
            <div className="w-3 h-3 bg-green-500 rounded"></div>
            <span>Buy Dominant</span>
          </span>
          <span className="flex items-center space-x-1">
            <div className="w-3 h-3 bg-red-500 rounded"></div>
            <span>Sell Dominant</span>
          </span>
          <span className="flex items-center space-x-1">
            <div className="w-3 h-3 bg-blue-500 rounded"></div>
            <span>Balanced</span>
          </span>
        </div>
      </div>

      {/* Heatmap Container */}
      <div className="flex-1 overflow-auto">
        <div className="min-w-max">
          {/* Time Header */}
          <div className="sticky top-0 bg-gray-800 border-b border-gray-700 z-10">
            <div className="flex">
              <div className="w-20 p-2 border-r border-gray-700 text-xs font-semibold text-gray-300 text-center">
                PRICE
              </div>
              {timeRange.map((time) => (
                <div key={time} className="w-24 p-2 border-r border-gray-700 text-xs font-semibold text-gray-300 text-center">
                  {new Date(time).toLocaleTimeString('en-US', {
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </div>
              ))}
            </div>
          </div>

          {/* Price Rows with Heatmap Cells */}
          <div className="relative">
            {priceRange.map((price) => (
              <div key={price} className="flex border-b border-gray-800 hover:bg-gray-800 hover:bg-opacity-30">
                {/* Price Label */}
                <div className="w-20 p-2 border-r border-gray-700 bg-gray-850 sticky left-0 z-5">
                  <div className="text-xs font-mono font-semibold text-yellow-300 text-center">
                    {price.toFixed(2)}
                  </div>
                </div>

                {/* Volume Cells for each time */}
                {timeRange.map((time) => {
                  const cellData = matrix[time]?.[price];
                  if (!cellData) return (
                    <div key={`${time}-${price}`} className="w-24 h-8 border-r border-gray-800" />
                  );

                  const bgColor = getHeatmapColor(cellData.buyVolume, cellData.sellVolume, maxVolume);
                  const hasVolume = cellData.totalVolume > 0;

                  return (
                    <div
                      key={`${time}-${price}`}
                      className="w-24 h-8 border-r border-gray-800 relative cursor-crosshair transition-all duration-150 hover:border-yellow-400"
                      style={{ backgroundColor: bgColor }}
                      onMouseEnter={() => handleCellHover(time, price, cellData)}
                      onMouseLeave={handleCellLeave}
                    >
                      {hasVolume && (
                        <div className="absolute inset-0 flex items-center justify-center text-xs font-mono">
                          {/* Bid x Ask format like Sierra Chart */}
                          <div className="text-center leading-tight">
                            {cellData.buyVolume > 0 && cellData.sellVolume > 0 ? (
                              <div className="text-white font-bold">
                                <span className="text-green-300">{formatVolume(cellData.buyVolume)}</span>
                                <span className="text-gray-400 mx-1">x</span>
                                <span className="text-red-300">{formatVolume(cellData.sellVolume)}</span>
                              </div>
                            ) : cellData.buyVolume > 0 ? (
                              <div className="text-green-300 font-bold">
                                {formatVolume(cellData.buyVolume)}
                              </div>
                            ) : cellData.sellVolume > 0 ? (
                              <div className="text-red-300 font-bold">
                                {formatVolume(cellData.sellVolume)}
                              </div>
                            ) : null}
                          </div>
                          
                          {/* Show imbalance indicator for significant imbalances */}
                          {Math.abs(cellData.imbalance) > cellData.totalVolume * 0.3 && (
                            <div className="absolute top-0 right-0 w-1 h-1 rounded-full bg-yellow-400"></div>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Hover Info Panel */}
      {hoveredCell && (
        <div className="absolute top-20 left-4 bg-gray-800 border border-gray-600 rounded p-3 text-xs z-20 min-w-48">
          <div className="text-white font-bold mb-2">Volume Details</div>
          <div className="space-y-1 text-gray-300">
            <div>Time: {new Date(hoveredCell.time).toLocaleTimeString()}</div>
            <div>Price: {hoveredCell.price.toFixed(2)}</div>
            <div className="text-green-400">Buy Volume: {formatVolume(hoveredCell.data.buyVolume)}</div>
            <div className="text-red-400">Sell Volume: {formatVolume(hoveredCell.data.sellVolume)}</div>
            <div>Total: {formatVolume(hoveredCell.data.totalVolume)}</div>
            <div className={hoveredCell.data.imbalance >= 0 ? 'text-green-400' : 'text-red-400'}>
              Imbalance: {hoveredCell.data.imbalance >= 0 ? '+' : ''}{formatVolume(hoveredCell.data.imbalance)}
            </div>
            <div>
              Ratio: {hoveredCell.data.totalVolume > 0 
                ? `${Math.round((hoveredCell.data.buyVolume / hoveredCell.data.totalVolume) * 100)}% Buy`
                : 'N/A'
              }
            </div>
          </div>
        </div>
      )}

      {/* Footer Stats */}
      <div className="bg-gray-800 border-t border-gray-700 p-2 flex justify-between items-center text-xs">
        <div className="flex space-x-6 text-gray-400">
          <span>Time Bars: <span className="text-blue-400 font-semibold">{timeRange.length}</span></span>
          <span>Price Levels: <span className="text-blue-400 font-semibold">{priceRange.length}</span></span>
          <span>Max Volume: <span className="text-blue-400 font-semibold">{formatVolume(maxVolume)}</span></span>
        </div>
        <div className="text-gray-400">
          <span>Footprint Heatmap - Real-time Volume Analysis</span>
        </div>
      </div>
    </div>
  );
};

export default FootprintChart;
