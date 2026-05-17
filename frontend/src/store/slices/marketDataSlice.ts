import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface MarketQuote {
  instrument_token: string;
  last_price: number;
  change: number;
  change_percent: number;
  volume: number;
  buy_quantity: number;
  sell_quantity: number;
  ohlc: {
    open: number;
    high: number;
    low: number;
    close: number;
  };
  depth: {
    buy: Array<{ price: number; quantity: number; orders: number }>;
    sell: Array<{ price: number; quantity: number; orders: number }>;
  };
}

export interface HistoricalData {
  instrument_token: string;
  interval: string;
  from_date: string;
  to_date: string;
  candles: Array<{
    date: string;
    open: number;
    high: number;
    low: number;
    close: number;
    volume: number;
    oi?: number;
  }>;
}

interface MarketDataState {
  quotes: Record<string, MarketQuote>;
  historicalData: Record<string, HistoricalData>;
  watchlist: string[];
  isLoading: boolean;
  error: string | null;
  lastUpdated: string | null;
}

const initialState: MarketDataState = {
  quotes: {},
  historicalData: {},
  watchlist: ['256265', '260105'], // NIFTY and BANKNIFTY by default
  isLoading: false,
  error: null,
  lastUpdated: null,
};

export const marketDataSlice = createSlice({
  name: 'marketData',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    updateQuote: (state, action: PayloadAction<MarketQuote>) => {
      const quote = action.payload;
      state.quotes[quote.instrument_token] = quote;
      state.lastUpdated = new Date().toISOString();
    },
    updateMultipleQuotes: (state, action: PayloadAction<MarketQuote[]>) => {
      action.payload.forEach(quote => {
        state.quotes[quote.instrument_token] = quote;
      });
      state.lastUpdated = new Date().toISOString();
    },
    setHistoricalData: (state, action: PayloadAction<HistoricalData>) => {
      const data = action.payload;
      const key = `${data.instrument_token}_${data.interval}`;
      state.historicalData[key] = data;
    },
    addToWatchlist: (state, action: PayloadAction<string>) => {
      if (!state.watchlist.includes(action.payload)) {
        state.watchlist.push(action.payload);
      }
    },
    removeFromWatchlist: (state, action: PayloadAction<string>) => {
      state.watchlist = state.watchlist.filter(token => token !== action.payload);
    },
    clearQuotes: (state) => {
      state.quotes = {};
    },
    clearError: (state) => {
      state.error = null;
    },
  },
});

export const {
  setLoading,
  setError,
  updateQuote,
  updateMultipleQuotes,
  setHistoricalData,
  addToWatchlist,
  removeFromWatchlist,
  clearQuotes,
  clearError,
} = marketDataSlice.actions;

// Selectors
export const selectMarketData = (state: { marketData: MarketDataState }) => state.marketData;
export const selectQuotes = (state: { marketData: MarketDataState }) => state.marketData.quotes;
export const selectQuote = (instrumentToken: string) => (state: { marketData: MarketDataState }) => 
  state.marketData.quotes[instrumentToken];
export const selectHistoricalData = (state: { marketData: MarketDataState }) => state.marketData.historicalData;
export const selectWatchlist = (state: { marketData: MarketDataState }) => state.marketData.watchlist;
export const selectMarketDataLoading = (state: { marketData: MarketDataState }) => state.marketData.isLoading;
export const selectMarketDataError = (state: { marketData: MarketDataState }) => state.marketData.error;

export default marketDataSlice.reducer;
