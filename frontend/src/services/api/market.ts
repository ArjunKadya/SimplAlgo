/**
 * Market Data API Module
 * Consolidates all market data functionality from kiteV3Api and enhancedMarketApi
 */

import { apiClient, unwrapApiResponse } from './client';
import type {
  MarketQuote,
  HistoricalData,
  Instrument,
  OptionChainItem,
  MarketDepth,
  HistoricalRequest,
  OptionChainRequest,
} from './types';

// ================================
// MARKET DATA ENDPOINTS
// ================================

export class MarketDataApi {
  
  /**
   * Get live quotes for instruments
   */
  async getQuotes(instruments: string[]): Promise<Record<string, MarketQuote>> {
    // Convert instruments to exchange:symbol format if needed
    const formattedInstruments = instruments.map(inst => {
      // If no exchange prefix, assume NSE
      if (!inst.includes(':')) {
        return `NSE:${inst}`;
      }
      return inst;
    });
    
    // Use official Kite Connect format: multiple 'i' parameters
    const params = new URLSearchParams();
    formattedInstruments.forEach(inst => params.append('i', inst));
    
    const response = await apiClient.get<any>(`/quote?${params.toString()}`);
    const result = unwrapApiResponse(response);
    
    // Return the data field which contains the quotes
    return result.data || result;
  }

  /**
   * Get single instrument quote
   */
  async getQuote(instrument: string): Promise<MarketQuote> {
    const quotes = await this.getQuotes([instrument]);
    const quote = quotes[instrument];
    if (!quote) {
      throw new Error(`Quote not found for instrument: ${instrument}`);
    }
    return quote;
  }

  /**
   * Get enhanced market data with additional analytics
   */
  async getEnhancedMarketData(symbols: string[]): Promise<MarketQuote[]> {
    try {
      // Try real API first
      const response = await apiClient.get<MarketQuote[]>('/market-data/live', {
        symbols: symbols.join(',')
      });
      return unwrapApiResponse(response);
    } catch (error) {
      console.log('Using fallback market data:', error);
      // Graceful fallback to basic quotes
      const quotes = await this.getQuotes(symbols);
      return Object.values(quotes);
    }
  }

  /**
   * Get historical data
   */
  async getHistoricalData(request: HistoricalRequest): Promise<HistoricalData[]> {
    const response = await apiClient.get<HistoricalData[]>(
      `/instruments/historical/${request.instrument_token}/${request.interval}`,
      {
        from: request.from,
        to: request.to,
        continuous: request.continuous?.toString(),
        oi: request.oi?.toString(),
      }
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get market depth for an instrument
   */
  async getMarketDepth(instrument: string): Promise<MarketDepth> {
    const response = await apiClient.get<MarketDepth>(`/market-depth/${instrument}`);
    return unwrapApiResponse(response);
  }

  /**
   * Get all tradable instruments
   */
  async getInstruments(exchange?: string): Promise<Instrument[]> {
    const params = exchange ? { exchange } : {};
    const response = await apiClient.get<Instrument[]>('/instruments', params);
    return unwrapApiResponse(response);
  }

  /**
   * Search instruments by keyword
   */
  async searchInstruments(query: string, exchange?: string): Promise<Instrument[]> {
    const response = await apiClient.get<Instrument[]>('/search/instruments', {
      q: query,
      exchange,
    });
    return unwrapApiResponse(response);
  }

  /**
   * Get option chain for underlying
   */
  async getOptionChain(request: OptionChainRequest): Promise<OptionChainItem[]> {
    const response = await apiClient.get<OptionChainItem[]>(
      `/instruments/options-chain/${request.tradingsymbol}`,
      request.expiry ? { expiry: request.expiry } : {}
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get LTP (Last Traded Price) for multiple instruments
   */
  async getLTP(instruments: string[]): Promise<Record<string, number>> {
    const response = await apiClient.get<Record<string, number>>('/ltp', {
      i: instruments.join(',')
    });
    return unwrapApiResponse(response);
  }

  /**
   * Get OHLC data for instruments
   */
  async getOHLC(instruments: string[]): Promise<Record<string, any>> {
    const response = await apiClient.get<Record<string, any>>('/ohlc', {
      i: instruments.join(',')
    });
    return unwrapApiResponse(response);
  }

  /**
   * Get real-time streaming data with fallback
   */
  async getStreamingData(symbols: string[]): Promise<MarketQuote[]> {
    try {
      // Try enhanced streaming endpoint
      const response = await apiClient.get<MarketQuote[]>('/streaming/quotes', {
        symbols: symbols.join(','),
        mode: 'full'
      });
      return unwrapApiResponse(response);
    } catch (error) {
      console.log('Streaming not available, using quotes:', error);
      // Fallback to regular quotes
      return this.getEnhancedMarketData(symbols);
    }
  }

  /**
   * Get watchlist quotes with enhanced data
   */
  async getWatchlistData(watchlistId: string): Promise<MarketQuote[]> {
    try {
      const response = await apiClient.get<MarketQuote[]>(`/watchlist/${watchlistId}/quotes`);
      return unwrapApiResponse(response);
    } catch (error) {
      console.log('Watchlist API not available:', error);
      // Return empty array if watchlist service not available
      return [];
    }
  }

  /**
   * Get market status for exchanges
   */
  async getMarketStatus(): Promise<Record<string, any>> {
    const response = await apiClient.get<Record<string, any>>('/market-status');
    return unwrapApiResponse(response);
  }

  /**
   * Get holidays for exchange
   */
  async getHolidays(exchange?: string): Promise<any[]> {
    const response = await apiClient.get<any[]>('/holidays', 
      exchange ? { exchange } : {}
    );
    return unwrapApiResponse(response);
  }
}

// ================================
// UTILITY FUNCTIONS
// ================================

/**
 * Calculate percentage change
 */
export function calculateChange(current: number, previous: number): {
  change: number;
  changePercent: number;
} {
  const change = current - previous;
  const changePercent = previous !== 0 ? (change / previous) * 100 : 0;
  
  return {
    change: Number(change.toFixed(2)),
    changePercent: Number(changePercent.toFixed(2)),
  };
}

/**
 * Format price for display
 */
export function formatPrice(price: number, decimals: number = 2): string {
  return price.toFixed(decimals);
}

/**
 * Get color for price change
 */
export function getPriceChangeColor(change: number): string {
  if (change > 0) return 'text-green-600';
  if (change < 0) return 'text-red-600';
  return 'text-gray-600';
}

/**
 * Validate instrument token format
 */
export function isValidInstrumentToken(token: string): boolean {
  return /^\d+$/.test(token) && token.length > 0;
}

// ================================
// EXPORTS
// ================================

export const marketDataApi = new MarketDataApi();
export default marketDataApi;
