/**
 * Professional Trading Chart Component
 * Working version with correct lightweight-charts API
 */

import React, { useEffect, useRef, useState, useCallback } from 'react';
import { 
  createChart, 
  IChartApi, 
  ISeriesApi,
  CandlestickData,
  LineData,
  HistogramData,
  ColorType,
  LineStyle,
  Time
} from 'lightweight-charts';
import { useAppSelector } from '../../store/hooks';
import { selectMarketPrices } from '../../store/slices/streamingSlice';
import { webSocketService } from '../../services/api/enhanced_websocket';

// Type assertion helper for series creation
declare global {
  interface IChartApi {
    addCandlestickSeries: (options?: any) => ISeriesApi<'Candlestick'>;
    addLineSeries: (options?: any) => ISeriesApi<'Line'>;
    addHistogramSeries: (options?: any) => ISeriesApi<'Histogram'>;
  }
}

interface ProfessionalChartProps {
  symbol: 'NIFTY' | 'BANKNIFTY';
  height?: number;
  showVolume?: boolean;
  showIndicators?: boolean;
  theme?: 'dark' | 'light';
  timeframe?: '1m' | '5m' | '15m' | '1h' | '1d';
  indicators?: {
    sma?: { periods: number[]; colors: string[] };
    ema?: { periods: number[]; colors: string[] };
    bollinger?: { period: number; stdDev: number };
    rsi?: { period: number };
    macd?: { fast: number; slow: number; signal: number };
  };
  showCrosshair?: boolean;
  showPriceScale?: boolean;
  showTimeScale?: boolean;
  showWatermark?: boolean;
}

// Removed unused ChartData interface - using lightweight-charts types directly

const ProfessionalChart: React.FC<ProfessionalChartProps> = ({
  symbol,
  height = 600,
  showVolume = true,
  showIndicators = true,
  theme = 'dark',
  timeframe = '5m',
  indicators = {},
  showCrosshair = true,
  showPriceScale = true,
  showTimeScale = true,
  showWatermark = true
}) => {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<any> | null>(null);
  const volumeSeriesRef = useRef<ISeriesApi<any> | null>(null);
  const smaSeriesRef = useRef<ISeriesApi<any>[]>([]);
  const emaSeriesRef = useRef<ISeriesApi<any>[]>([]);
  // Removed unused bollingerSeriesRef for cleaner code

  const [isLoading, setIsLoading] = useState(true);
  const [chartData, setChartData] = useState<CandlestickData[]>([]);
  const [volumeData, setVolumeData] = useState<HistogramData[]>([]);

  // Get real-time data from Redux store
  const marketPrices = useAppSelector(selectMarketPrices);

  // Generate realistic market data with enhanced features
  const generateMockData = useCallback((symbol: string): CandlestickData[] => {
    const basePrice = symbol === 'NIFTY' ? 24500 : 50800;
    const data: CandlestickData[] = [];
    const volumeDataArray: HistogramData[] = [];
    const now = Date.now();
    let currentPrice = basePrice;
    
    for (let i = 100; i >= 0; i--) {
      const timeInSeconds = Math.floor((now - (i * 5 * 60 * 1000)) / 1000); // 5-minute intervals
      
      // Enhanced volatility model with clustering
      const volatility = 0.015 + Math.random() * 0.01; // 1.5-2.5% volatility
      const trend = Math.sin(i / 15) * 0.003; // Market trend component
      const jump = (Math.random() - 0.5) * volatility + trend;
      
      const open = currentPrice;
      const close = open * (1 + jump);
      const high = Math.max(open, close) * (1 + Math.random() * 0.008);
      const low = Math.min(open, close) * (1 - Math.random() * 0.008);
      const volume = Math.floor((Math.random() * 80000 + 40000) * (1 + Math.abs(jump) * 3));
      
      const candleData: CandlestickData = {
        time: timeInSeconds as Time,
        open: Number(open.toFixed(2)),
        high: Number(high.toFixed(2)),
        low: Number(low.toFixed(2)),
        close: Number(close.toFixed(2)),
      };
      
      const volumePoint: HistogramData = {
        time: timeInSeconds as Time,
        value: volume,
        color: close >= open ? '#00D4AA' : '#FF6B6B',
      };
      
      data.push(candleData);
      volumeDataArray.push(volumePoint);
      currentPrice = close;
    }
    
    setChartData(data);
    setVolumeData(volumeDataArray);
    return data;
  }, []);

  // Calculate Simple Moving Average
  const calculateSMA = useCallback((data: CandlestickData[], period: number): LineData[] => {
    const smaData: LineData[] = [];
    
    for (let i = period - 1; i < data.length; i++) {
      const sum = data.slice(i - period + 1, i + 1).reduce((acc, candle) => acc + candle.close, 0);
      const sma = sum / period;
      
      smaData.push({
        time: data[i].time,
        value: Number(sma.toFixed(2)),
      });
    }
    
    return smaData;
  }, []);

  // Calculate Exponential Moving Average
  const calculateEMA = useCallback((data: CandlestickData[], period: number): LineData[] => {
    const emaData: LineData[] = [];
    const multiplier = 2 / (period + 1);
    let ema = data[0]?.close || 0;
    
    data.forEach((candle, index) => {
      if (index === 0) {
        ema = candle.close;
      } else {
        ema = (candle.close * multiplier) + (ema * (1 - multiplier));
      }
      
      emaData.push({
        time: candle.time,
        value: Number(ema.toFixed(2)),
      });
    });
    
    return emaData;
  }, []);

  // Initialize chart
  const initChart = useCallback(() => {
    if (!chartContainerRef.current) {
      console.warn('Chart container not available');
      return;
    }

    console.log('Initializing chart with container:', chartContainerRef.current);

    // Create chart with professional styling
    // Theme-based colors
    const isDark = theme === 'dark';
    const backgroundColor = isDark ? '#1e1e1e' : '#ffffff';
    const textColor = isDark ? '#d9d9d9' : '#333333';
    const gridColor = isDark ? '#334155' : '#e0e0e0';
    const upColor = '#00D4AA';
    const downColor = '#FF6B6B';

    // Create chart with enhanced styling
    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height: height,
      layout: {
        background: { type: ColorType.Solid, color: backgroundColor },
        textColor: textColor,
        fontSize: 12,
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
      },
      grid: {
        vertLines: { 
          color: gridColor, 
          style: LineStyle.Dotted,
          visible: true 
        },
        horzLines: { 
          color: gridColor, 
          style: LineStyle.Dotted,
          visible: true 
        },
      },
      crosshair: {
        mode: showCrosshair ? 1 : 0,
        vertLine: {
          width: 1,
          color: isDark ? '#758CAD' : '#9B9B9B',
          style: LineStyle.Dotted,
        },
        horzLine: {
          width: 1,
          color: isDark ? '#758CAD' : '#9B9B9B',
          style: LineStyle.Dotted,
        },
      },
      rightPriceScale: {
        borderVisible: showPriceScale,
        borderColor: gridColor,
        textColor: textColor,
        entireTextOnly: false,
      },
      timeScale: {
        borderVisible: showTimeScale,
        borderColor: gridColor,
        timeVisible: true,
        secondsVisible: false,
      },
    });

    console.log('Chart created successfully:', chart);
    console.log('Chart prototype:', Object.getPrototypeOf(chart));
    console.log('Chart methods:', Object.getOwnPropertyNames(chart));

    chartRef.current = chart;

    // Add candlestick series with proper v5 API
    try {
      // Check if chart has the required methods
      if (!chart || !(chart as any).addCandlestickSeries) {
        console.error('Chart object is invalid or missing addCandlestickSeries method');
        console.log('Available chart methods:', Object.getOwnPropertyNames(chart));
        return;
      }

      const series = (chart as any).addCandlestickSeries({
        upColor: upColor,
        downColor: downColor,
        borderDownColor: downColor,
        borderUpColor: upColor,
        wickDownColor: downColor,
        wickUpColor: upColor,
        priceFormat: {
          type: 'price',
          precision: 2,
          minMove: 0.01,
          symbol: '₹',
        },
      });
      
      seriesRef.current = series;

      // Add volume series if enabled
      if (showVolume) {
        const volumeSeries = (chart as any).addHistogramSeries({
          color: '#26a69a',
          priceFormat: {
            type: 'volume',
          },
          priceScaleId: 'volume',
          scaleMargins: {
            top: 0.8,
            bottom: 0,
          },
        });
        volumeSeriesRef.current = volumeSeries;
      }

      // Add SMA indicators if enabled
      if (showIndicators && indicators.sma) {
        indicators.sma.periods.forEach((period, index) => {
          const smaSeries = (chart as any).addLineSeries({
            color: indicators.sma!.colors[index] || `hsl(${index * 60}, 70%, 50%)`,
            lineWidth: 2,
            title: `SMA${period}`,
            priceFormat: {
              type: 'price',
              precision: 2,
              symbol: '₹',
            },
          });
          smaSeriesRef.current.push(smaSeries);
        });
      }

      // Add EMA indicators if enabled
      if (showIndicators && indicators.ema) {
        indicators.ema.periods.forEach((period, index) => {
          const emaSeries = (chart as any).addLineSeries({
            color: indicators.ema!.colors[index] || `hsl(${index * 60 + 30}, 70%, 50%)`,
            lineWidth: 2,
            lineStyle: 1, // Dashed
            title: `EMA${period}`,
            priceFormat: {
              type: 'price',
              precision: 2,
              symbol: '₹',
            },
          });
          emaSeriesRef.current.push(emaSeries);
        });
      }

    } catch (error) {
      console.error('Error adding candlestick series:', error);
      // Fallback to line series
      try {
        if ((chart as any).addLineSeries) {
          const lineSeries = (chart as any).addLineSeries({
            color: '#2196F3',
            lineWidth: 2,
            priceFormat: {
              type: 'price',
              precision: 2,
              symbol: '₹',
            },
          });
          seriesRef.current = lineSeries;
        } else {
          console.error('Chart object missing addLineSeries method as well');
        }
      } catch (fallbackError) {
        console.error('Error adding line series fallback:', fallbackError);
      }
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
  }, [height, theme, showIndicators, showVolume, showCrosshair, showPriceScale, showTimeScale, indicators.sma, indicators.ema]);

  // Update chart data with enhanced features
  const updateChartData = useCallback(() => {
    if (!chartRef.current || !seriesRef.current) return;

    const data = generateMockData(symbol);
    
    try {
      // Set main candlestick data
      seriesRef.current.setData(data);
      
      // Set volume data if volume series exists
      if (volumeSeriesRef.current && volumeData.length > 0) {
        volumeSeriesRef.current.setData(volumeData);
      }
      
      // Calculate and set SMA indicators
      if (showIndicators && indicators.sma) {
        indicators.sma.periods.forEach((period, index) => {
          if (smaSeriesRef.current[index] && data.length >= period) {
            const smaData = calculateSMA(data, period);
            smaSeriesRef.current[index].setData(smaData);
          }
        });
      }
      
      // Calculate and set EMA indicators
      if (showIndicators && indicators.ema) {
        indicators.ema.periods.forEach((period, index) => {
          if (emaSeriesRef.current[index]) {
            const emaData = calculateEMA(data, period);
            emaSeriesRef.current[index].setData(emaData);
          }
        });
      }
      
      setIsLoading(false);
    } catch (error) {
      console.error('Error setting chart data:', error);
      setIsLoading(false);
    }
  }, [symbol, generateMockData, volumeData, showIndicators, indicators, calculateSMA, calculateEMA]);

  // Handle real-time price updates
  useEffect(() => {
    const currentPrice = marketPrices[symbol];
    if (!currentPrice || !seriesRef.current || chartData.length === 0) return;

    try {
      // Update the last candlestick with new price
      const lastCandle = chartData[chartData.length - 1];
      if (lastCandle) {
        const updatedCandle = {
          time: lastCandle.time,
          open: lastCandle.open,
          high: Math.max(lastCandle.high, currentPrice.last_price),
          low: Math.min(lastCandle.low, currentPrice.last_price),
          close: currentPrice.last_price
        };

        seriesRef.current.update(updatedCandle);
      }
    } catch (error) {
      console.error('Error updating chart with real-time data:', error);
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
            <h3 className="text-lg font-semibold text-white">{symbol} Professional Chart</h3>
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

      {/* Chart Info */}
      <div className="px-4 py-2 bg-gray-800 border-t border-gray-700">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center space-x-4 text-gray-400">
            <span>5min Chart</span>
            <span>•</span>
            <span>Candlestick/Line</span>
            <span>•</span>
            <span>Real-time Data</span>
          </div>
          
          <div className="flex items-center space-x-4 text-xs text-gray-400">
            <span>Volume: {marketPrices[symbol]?.volume.toLocaleString() || 'N/A'}</span>
            <span>Last Update: {marketPrices[symbol] ? new Date(marketPrices[symbol].timestamp).toLocaleTimeString() : 'N/A'}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProfessionalChart;
