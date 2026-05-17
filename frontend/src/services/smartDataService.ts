/**
 * Smart Data Client Service
 * Implements intelligent data fetching with automatic fallback strategy
 * Aligned with backend SQLite cache + API fetch architecture
 */

import { apiClient } from './api/client';

export interface DataQuality {
  source: 'live_api' | 'historical_cache' | 'generated_historical' | 'fallback_sample' | 'api_extracted';
  freshness: number;  // 0.0 to 1.0
  completeness: number; // 0.0 to 1.0
  accuracy: number;   // 0.0 to 1.0
  timestamp: string;
}

export interface SmartDataResponse<T> {
  status: 'success' | 'error';
  data: T;
  metadata: {
    instrument_token: number;
    interval: string;
    records: number;
    days?: number;
    from_date?: string;
    to_date?: string;
  };
  quality?: DataQuality;
}

export interface CandleData {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface ChartData {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface MicrostructureData {
  timestamp: string;
  price: number;
  volume: number;
  high: number;
  low: number;
  vwap: number;
  price_change: number;
  spread: number;
  spread_bps: number;
}

export interface MarketSession {
  session: 'live' | 'after_hours' | 'pre_market' | 'weekend';
  is_live: boolean;
  timestamp: string;
  recommended_strategy: string;
}

export class SmartDataService {
  private cache: Map<string, { data: any; timestamp: number; ttl: number }>;

  constructor() {
    this.cache = new Map();
  }

  /**
   * Get smart data with automatic fallback
   * Uses intelligent caching and fallback strategy
   */
  async getSmartData(
    instrumentToken: number,
    interval: string = 'day',
    days: number = 30,
    forceLive: boolean = false,
    includeQuality: boolean = true
  ): Promise<SmartDataResponse<CandleData[]>> {
    const cacheKey = `smart_${instrumentToken}_${interval}_${days}`;
    
    // Check cache first (unless forcing live)
    if (!forceLive) {
      const cached = this.getFromCache(cacheKey);
      if (cached) {
        return cached;
      }
    }

    try {
      console.log(`🔄 Fetching smart data for ${instrumentToken} (${interval}, ${days}d)`);
      
      const url = `/smart/data/${instrumentToken}`;
      const params = {
        interval,
        days: days.toString(),
        force_live: forceLive.toString(),
        include_quality: includeQuality.toString()
      };
      
      const response = await apiClient.get<SmartDataResponse<CandleData[]>>(
        url,
        params
      );

      // The API client extracts the 'data' field automatically, so response.data is directly the candle array
      if (Array.isArray(response.data)) {
        // Transform the extracted array back into the smart data format for consistency
        const smartDataResponse: SmartDataResponse<CandleData[]> = {
          status: 'success',
          data: response.data,
          metadata: {
            instrument_token: instrumentToken,
            interval: interval,
            days: days,
            records: response.data.length,
            from_date: new Date(Date.now() - days * 24 * 60 * 60 * 1000).toISOString(),
            to_date: new Date().toISOString()
          },
          quality: {
            source: 'api_extracted',
            freshness: 1.0,
            completeness: 1.0,
            accuracy: 1.0,
            timestamp: new Date().toISOString()
          }
        };

        console.log(`✅ Smart data loaded: ${smartDataResponse.data.length} records`);
        this.setCache(cacheKey, smartDataResponse, this.getCacheTTL('api'));
        return smartDataResponse;
      }

      // If response.data is not an array, it might be the full smart data response
      if (response && response.data && typeof response.data === 'object' && response.data.status === 'success') {
        this.setCache(cacheKey, response.data, this.getCacheTTL(response.data.quality?.source));
        console.log(`✅ Smart data loaded: ${response.data.data.length} records`);
        return response.data;
      }

      console.warn(`⚠️ Unexpected response structure for ${instrumentToken}`);
      throw new Error(`Invalid response for token ${instrumentToken}`);
    } catch (error) {
      console.error(`❌ Smart data fetch failed for ${instrumentToken}:`, error);
      
      // Try to return cached data as fallback
      const cached = this.getFromCache(cacheKey);
      if (cached) {
        console.log(`🔄 Returning cached data as fallback for ${instrumentToken}`);
        return cached;
      }
      
      throw error;
    }
  }

  /**
   * Get optimized chart data
   * Specifically formatted for chart components
   */
  async getChartData(
    instrumentToken: number,
    interval: string = 'day',
    period: string = '1M'
  ): Promise<SmartDataResponse<ChartData[]>> {
    const cacheKey = `chart_${instrumentToken}_${interval}_${period}`;
    
    const cached = this.getFromCache(cacheKey);
    if (cached) {
      console.log('📦 Using cached chart data');
      return cached;
    }

    try {
      console.log(`📈 Fetching chart data for ${instrumentToken} (${interval}, ${period})`);
      
      const response = await apiClient.get<SmartDataResponse<ChartData[]>>(
        `/smart/chart-data/${instrumentToken}`,
        { interval, period }
      );

      if (response.data.status === 'success') {
        this.setCache(cacheKey, response.data, 300000); // 5 minutes for chart data
        console.log(`📈 Chart data fetched: ${response.data.data.length} points`);
      }

      return response.data;
    } catch (error) {
      console.error('❌ Chart data fetch failed:', error);
      
      // Fallback to cached data
      const cached = this.getFromCache(cacheKey);
      if (cached) {
        return cached;
      }
      
      throw error;
    }
  }

  /**
   * Get microstructure data for order flow analysis
   */
  async getMicrostructureData(
    instrumentToken: number,
    hours: number = 6
  ): Promise<SmartDataResponse<MicrostructureData[]>> {
    const cacheKey = `microstructure_${instrumentToken}_${hours}h`;
    
    try {
      console.log(`🔬 Fetching microstructure data for ${instrumentToken} (${hours}h)`);
      
      const response = await apiClient.get<SmartDataResponse<MicrostructureData[]>>(
        `/smart/microstructure-data/${instrumentToken}`,
        { hours: hours.toString() }
      );

      if (response.data.status === 'success') {
        this.setCache(cacheKey, response.data, 60000); // 1 minute for microstructure
        console.log(`🔬 Microstructure data fetched: ${response.data.data.length} points`);
      }

      return response.data;
    } catch (error) {
      console.error('❌ Microstructure data fetch failed:', error);
      throw error;
    }
  }

  /**
   * Get current market session info
   */
  async getMarketSession(): Promise<{ status: string; data: MarketSession }> {
    const cacheKey = 'market_session';
    
    const cached = this.getFromCache(cacheKey);
    if (cached) {
      return cached;
    }

    try {
      const response = await apiClient.get<{ status: string; data: MarketSession }>(
        '/smart/market-session'
      );

      if (response.data.status === 'success') {
        this.setCache(cacheKey, response.data, 60000); // 1 minute cache
      }

      return response.data;
    } catch (error) {
      console.error('❌ Market session fetch failed:', error);
      throw error;
    }
  }

  /**
   * Get data quality report
   */
  async getQualityReport(): Promise<any> {
    try {
      const response = await apiClient.get('/smart/quality-report');
      return response.data;
    } catch (error) {
      console.error('❌ Quality report fetch failed:', error);
      throw error;
    }
  }

  /**
   * Preload cache for multiple instruments
   */
  async preloadCache(instrumentTokens: number[], days: number = 90): Promise<any> {
    try {
      console.log(`🚀 Preloading cache for ${instrumentTokens.length} instruments`);
      
      const response = await apiClient.post('/smart/preload-cache', {
        instrument_tokens: instrumentTokens,
        days
      });

      console.log('✅ Cache preload completed');
      return response.data;
    } catch (error) {
      console.error('❌ Cache preload failed:', error);
      throw error;
    }
  }

  /**
   * Enhanced method for Trading Dashboard
   * Combines multiple data sources intelligently
   */
  async getTradingDashboardData(instrumentTokens: number[]): Promise<{
    marketData: Record<number, CandleData[]>;
    chartData: Record<number, ChartData[]>;
    quality: Record<number, DataQuality>;
  }> {
    const results = {
      marketData: {} as Record<number, CandleData[]>,
      chartData: {} as Record<number, ChartData[]>,
      quality: {} as Record<number, DataQuality>
    };

    // Fetch data for all instruments in parallel
    const promises = instrumentTokens.map(async (token) => {
      try {
        // Get both smart data and chart data
        const [smartData, chartData] = await Promise.all([
          this.getSmartData(token, 'day', 30),
          this.getChartData(token, 'day', '1M')
        ]);

        if (smartData.status === 'success') {
          results.marketData[token] = smartData.data;
          if (smartData.quality) {
            results.quality[token] = smartData.quality;
          }
        }

        if (chartData.status === 'success') {
          results.chartData[token] = chartData.data;
        }
      } catch (error) {
        console.error(`Failed to fetch data for token ${token}:`, error);
      }
    });

    await Promise.all(promises);
    return results;
  }

  /**
   * Cache management methods
   */
  private getFromCache(key: string): any {
    const cached = this.cache.get(key);
    if (cached && Date.now() < cached.timestamp + cached.ttl) {
      return cached.data;
    }
    
    if (cached) {
      this.cache.delete(key);
    }
    
    return null;
  }

  private setCache(key: string, data: any, ttl: number): void {
    this.cache.set(key, {
      data,
      timestamp: Date.now(),
      ttl
    });
  }

  private getCacheTTL(source?: string): number {
    // Dynamic TTL based on data source
    switch (source) {
      case 'live_api':
        return 30000;  // 30 seconds for live data
      case 'historical_cache':
        return 300000; // 5 minutes for cached data
      case 'generated_historical':
        return 600000; // 10 minutes for generated data
      default:
        return 180000; // 3 minutes default
    }
  }

  /**
   * Clear cache
   */
  clearCache(): void {
    this.cache.clear();
    console.log('🗑️ Cache cleared');
  }

  /**
   * Get cache stats
   */
  getCacheStats(): { size: number; keys: string[] } {
    return {
      size: this.cache.size,
      keys: Array.from(this.cache.keys())
    };
  }
}

// Global instance
export const smartDataService = new SmartDataService();
