/**
 * Professional TradingView-style Chart Component
 * Features: Candlestick charts, volume, indicators, real-time updates
 */

import React, { useEffect, useRef, useState, useCallback } from 'react';
import { 
  createChart, 
  IChartApi, 
  ISeriesApi, 
  LineData, 
  HistogramData,
  ColorType,
  LineStyle,
  Time,
  CandlestickSeries,
  LineSeries,
  HistogramSeries
} from 'lightweight-charts';
import { useAppSelector } from '../../store/hooks';
import { selectMarketPrices, selectPriceHistory } from '../../store/slices/streamingSlice';
import { webSocketService } from '../../services/api/enhanced_websocket';

interface TradingViewChartProps {
  symbol: 'NIFTY' | 'BANKNIFTY';
  height?: number;
  showVolume?: boolean;
  showIndicators?: boolean;
  timeframe?: '1m' | '5m' | '15m' | '1h' | '1d';
}

interface CandleData {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume?: number;
}

const TradingViewChart: React.FC<TradingViewChartProps> = ({
  symbol,
  height = 600,
  showVolume = true,
  showIndicators = true,
  timeframe = '5m'
}) => {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const candlestickSeriesRef = useRef<ISeriesApi<'Candlestick'> | null>(null);
  const volumeSeriesRef = useRef<ISeriesApi<'Histogram'> | null>(null);
  const emaSeriesRef = useRef<ISeriesApi<'Line'> | null>(null);
  const smaSeriesRef = useRef<ISeriesApi<'Line'> | null>(null);

  const [isLoading, setIsLoading] = useState(true);
  const [chartData, setChartData] = useState<CandleData[]>([]);

  // Get real-time data from Redux store
  const marketPrices = useAppSelector(selectMarketPrices);
  const priceHistory = useAppSelector(selectPriceHistory);

  // Initialize chart
  const initChart = useCallback(() => {
    if (!chartContainerRef.current) return;

    // Create chart with professional styling
    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height: height,
      layout: {
        background: { type: ColorType.Solid, color: '#1e1e1e' },
        textColor: '#d9d9d9',
      },
      grid: {
        vertLines: { color: '#334155', style: LineStyle.Dotted },
        horzLines: { color: '#334155', style: LineStyle.Dotted },
      },
      crosshair: {
        mode: 1,
        vertLine: {
          width: 1,
          color: '#758BFD',
          style: LineStyle.Solid,
        },
        horzLine: {
          width: 1,
          color: '#758BFD',
          style: LineStyle.Solid,
        },
      },
      rightPriceScale: {
        scaleMargins: { top: 0.1, bottom: showVolume ? 0.4 : 0.1 },
        borderVisible: false,
      },
      timeScale: {
        borderVisible: false,
        barSpacing: 6,
        timeVisible: true,
        secondsVisible: true,
      },
    });

    chartRef.current = chart;

    // Add candlestick series with error handling
    try {
      const candlestickSeries = chart.addSeries(CandlestickSeries, {
        upColor: '#00D4AA',
        downColor: '#FF6B6B',
        borderDownColor: '#FF6B6B',
        borderUpColor: '#00D4AA',
        wickDownColor: '#FF6B6B',
        wickUpColor: '#00D4AA',
        priceFormat: {
          type: 'price',
          precision: 2,
        },
      });
      candlestickSeriesRef.current = candlestickSeries;

      // Add volume series if enabled
      if (showVolume) {
        const volumeSeries = chart.addSeries(HistogramSeries, {
          color: '#26a69a',
          priceFormat: {
            type: 'volume',
          },
          priceScaleId: 'volume',
        });
        volumeSeriesRef.current = volumeSeries;
      }

      // Add indicators if enabled
      if (showIndicators) {
        // EMA 20
        const emaSeries = chart.addSeries(LineSeries, {
          color: '#FF6B35',
          lineWidth: 2,
          title: 'EMA 20',
          priceFormat: {
            type: 'price',
            precision: 2,
          },
        });
        emaSeriesRef.current = emaSeries;

        // SMA 50
        const smaSeries = chart.addSeries(LineSeries, {
          color: '#4ECDC4',
          lineWidth: 2,
          title: 'SMA 50',
          priceFormat: {
            type: 'price',
            precision: 2,
          },
        });
        smaSeriesRef.current = smaSeries;
      }
    } catch (error) {
      console.error('Error initializing chart series:', error);
    }

    // Handle resize
    const handleResize = () => {
      if (chartContainerRef.current && chart) {
        chart.applyOptions({
          width: chartContainerRef.current.clientWidth,
        });
      }
    };

    window.addEventListener('resize', handleResize);
    
    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, [height, showVolume, showIndicators]);

  // Generate mock historical data
  const generateMockData = useCallback((symbol: string): CandleData[] => {
    const basePrice = symbol === 'NIFTY' ? 24500 : 50800;
    const data: CandleData[] = [];
    const now = Date.now();
    
    for (let i = 100; i >= 0; i--) {
      const time = now - (i * 5 * 60 * 1000); // 5-minute intervals
      const volatility = Math.random() * 0.02; // 2% volatility
      
      const open = basePrice * (1 + (Math.random() - 0.5) * volatility);
      const close = open * (1 + (Math.random() - 0.5) * volatility);
      const high = Math.max(open, close) * (1 + Math.random() * 0.01);
      const low = Math.min(open, close) * (1 - Math.random() * 0.01);
      const volume = Math.random() * 100000 + 50000;
      
      data.push({
        time: Math.floor(time / 1000),
        open: Number(open.toFixed(2)),
        high: Number(high.toFixed(2)),
        low: Number(low.toFixed(2)),
        close: Number(close.toFixed(2)),
        volume: Math.floor(volume)
      });
    }
    
    return data;
  }, []);

  // Calculate moving averages
  const calculateEMA = (data: CandleData[], period: number): LineData[] => {
    const ema: LineData[] = [];
    let multiplier = 2 / (period + 1);
    let previousEMA = data[0]?.close || 0;
    
    data.forEach((candle, index) => {
      if (index === 0) {
        previousEMA = candle.close;
      } else {
        previousEMA = (candle.close * multiplier) + (previousEMA * (1 - multiplier));
      }
      
      ema.push({
        time: candle.time as Time,
        value: Number(previousEMA.toFixed(2))
      });
    });
    
    return ema;
  };

  const calculateSMA = (data: CandleData[], period: number): LineData[] => {
    const sma: LineData[] = [];
    
    for (let i = period - 1; i < data.length; i++) {
      const sum = data.slice(i - period + 1, i + 1)
        .reduce((acc, candle) => acc + candle.close, 0);
      const average = sum / period;
      
      sma.push({
        time: data[i].time as Time,
        value: Number(average.toFixed(2))
      });
    }
    
    return sma;
  };

  // Update chart data
  const updateChartData = useCallback(() => {
    if (!chartRef.current || !candlestickSeriesRef.current) return;

    // Use real data if available, otherwise use mock data
    let data: CandleData[];
    
    if (priceHistory[symbol] && priceHistory[symbol].length > 0) {
      // Convert real-time price data to candlestick format
      data = priceHistory[symbol].map((tick, index) => ({
        time: Math.floor(new Date(tick.timestamp).getTime() / 1000),
        open: tick.last_price * (1 + (Math.random() - 0.5) * 0.001), // Simulate OHLC
        high: tick.last_price * (1 + Math.random() * 0.005),
        low: tick.last_price * (1 - Math.random() * 0.005),
        close: tick.last_price,
        volume: tick.volume
      }));
    } else {
      data = generateMockData(symbol);
    }

    setChartData(data);

    // Update candlestick series
    const candlestickData = data.map(candle => ({
      ...candle,
      time: candle.time as Time
    }));
    candlestickSeriesRef.current.setData(candlestickData);

    // Update volume series
    if (volumeSeriesRef.current && showVolume) {
      const volumeData: HistogramData[] = data.map(candle => ({
        time: candle.time as Time,
        value: candle.volume || 0,
        color: candle.close >= candle.open ? '#00D4AA80' : '#FF6B6B80'
      }));
      volumeSeriesRef.current.setData(volumeData);
    }

    // Update indicators
    if (showIndicators) {
      if (emaSeriesRef.current) {
        const emaData = calculateEMA(data, 20);
        emaSeriesRef.current.setData(emaData);
      }
      
      if (smaSeriesRef.current) {
        const smaData = calculateSMA(data, 50);
        smaSeriesRef.current.setData(smaData);
      }
    }

    setIsLoading(false);
  }, [symbol, priceHistory, showVolume, showIndicators, generateMockData]);

  // Handle real-time price updates
  useEffect(() => {
    const currentPrice = marketPrices[symbol];
    if (!currentPrice || !candlestickSeriesRef.current) return;

    // Update the last candlestick with new price
    const lastCandle = chartData[chartData.length - 1];
    if (lastCandle) {
      const updatedCandle: CandleData = {
        ...lastCandle,
        close: currentPrice.last_price,
        high: Math.max(lastCandle.high, currentPrice.last_price),
        low: Math.min(lastCandle.low, currentPrice.last_price),
        volume: currentPrice.volume
      };

      candlestickSeriesRef.current.update({
        time: updatedCandle.time as Time,
        open: updatedCandle.open,
        high: updatedCandle.high,
        low: updatedCandle.low,
        close: updatedCandle.close
      });
    }
  }, [marketPrices, symbol, chartData]);

  // Initialize chart and data
  useEffect(() => {
    const cleanup = initChart();
    
    // Subscribe to real-time data
    if (symbol) {
      webSocketService.subscribe(`market_data_${symbol}`, (data: any) => {
        // Handle real-time data updates
        console.log('Real-time market data:', data);
      });
    }
    
    return cleanup;
  }, [initChart, symbol]);

  // Update chart data when component mounts or symbol changes
  useEffect(() => {
    updateChartData();
  }, [updateChartData]);

  return (
    <div className="bg-gray-900 rounded-lg border border-gray-700 overflow-hidden">
      {/* Chart Header */}
      <div className="px-4 py-3 bg-gray-800 border-b border-gray-700">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h3 className="text-lg font-semibold text-white">{symbol}</h3>
            {marketPrices[symbol] && (
              <div className="flex items-center space-x-2">
                <span className="text-2xl font-bold text-white">
                  ₹{marketPrices[symbol].last_price.toLocaleString()}
                </span>
                <span className={`text-sm font-medium px-2 py-1 rounded ${
                  marketPrices[symbol].change >= 0 
                    ? 'text-green-400 bg-green-400/10' 
                    : 'text-red-400 bg-red-400/10'
                }`}>
                  {marketPrices[symbol].change >= 0 ? '+' : ''}
                  {marketPrices[symbol].change.toFixed(2)} ({marketPrices[symbol].change_percent.toFixed(2)}%)
                </span>
              </div>
            )}
          </div>
          
          <div className="flex items-center space-x-2">
            {isLoading && (
              <div className="flex items-center space-x-2 text-gray-400">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500"></div>
                <span className="text-sm">Loading...</span>
              </div>
            )}
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-xs text-green-400">Live</span>
            </div>
          </div>
        </div>
      </div>

      {/* Chart Container */}
      <div 
        ref={chartContainerRef}
        className="relative"
        style={{ height: `${height}px` }}
      />

      {/* Chart Controls */}
      <div className="px-4 py-2 bg-gray-800 border-t border-gray-700">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center space-x-4">
            <span className="text-gray-400">Timeframe:</span>
            <div className="flex space-x-1">
              {['1m', '5m', '15m', '1h', '1d'].map((tf) => (
                <button
                  key={tf}
                  className={`px-2 py-1 rounded text-xs font-medium ${
                    timeframe === tf
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                  }`}
                >
                  {tf}
                </button>
              ))}
            </div>
          </div>
          
          <div className="flex items-center space-x-4 text-xs text-gray-400">
            {showIndicators && (
              <>
                <div className="flex items-center space-x-1">
                  <div className="w-2 h-2 bg-orange-500 rounded"></div>
                  <span>EMA 20</span>
                </div>
                <div className="flex items-center space-x-1">
                  <div className="w-2 h-2 bg-teal-500 rounded"></div>
                  <span>SMA 50</span>
                </div>
              </>
            )}
            <span>Volume: {marketPrices[symbol]?.volume.toLocaleString() || 'N/A'}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TradingViewChart;
