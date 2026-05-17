import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface StreamingTick {
  instrument_token: string;
  symbol: string;
  last_price: number;
  change: number;
  change_percent: number;
  volume: number;
  timestamp: string;
}

export interface PortfolioUpdate {
  total_pnl: number;
  daily_pnl: number;
  positions_count: number;
  margin_used: number;
  margin_available: number;
  timestamp: string;
}

export interface StrategySignal {
  strategy: string;
  symbol: string;
  signal: 'BUY' | 'SELL' | 'HOLD';
  confidence: number;
  entry_price: number;
  target_price: number;
  stop_loss: number;
  timestamp: string;
}

export interface MLPredictionUpdate {
  symbol: string;
  predicted_direction: string;
  confidence: number;
  probability_up: number;
  probability_down: number;
  volatility_forecast: number;
  model_accuracy: number;
  timestamp: string;
}

export interface ConnectionStatus {
  status: 'connecting' | 'connected' | 'disconnected' | 'reconnecting' | 'failed';
  clientId: string;
  connectedAt?: string;
  disconnectedAt?: string;
  reconnectAttempt?: number;
  error?: string;
}

interface StreamingState {
  connection: ConnectionStatus;
  subscriptions: string[];
  
  // Real-time data streams
  marketPrices: Record<string, StreamingTick>;
  portfolioData: PortfolioUpdate | null;
  latestSignals: StrategySignal[];
  mlPredictions: Record<string, MLPredictionUpdate>;
  
  // Historical data (last 100 updates per stream)
  priceHistory: Record<string, StreamingTick[]>;
  signalHistory: StrategySignal[];
  
  // UI state
  isLoading: boolean;
  error: string | null;
  lastUpdate: string | null;
}

const initialState: StreamingState = {
  connection: {
    status: 'disconnected',
    clientId: ''
  },
  subscriptions: [],
  marketPrices: {},
  portfolioData: null,
  latestSignals: [],
  mlPredictions: {},
  priceHistory: {},
  signalHistory: [],
  isLoading: false,
  error: null,
  lastUpdate: null,
};

const streamingSlice = createSlice({
  name: 'streaming',
  initialState,
  reducers: {
    setConnectionStatus: (state, action: PayloadAction<ConnectionStatus>) => {
      state.connection = action.payload;
      state.error = null;
    },
    
    updateStreamingData: (state, action: PayloadAction<{
      channel: string;
      data: any;
      timestamp: string;
    }>) => {
      const { channel, data, timestamp } = action.payload;
      state.lastUpdate = timestamp;
      
      switch (channel) {
        case 'nifty_prices':
        case 'banknifty_prices':
          const priceData = data as StreamingTick;
          state.marketPrices[priceData.symbol] = priceData;
          
          // Update price history
          if (!state.priceHistory[priceData.symbol]) {
            state.priceHistory[priceData.symbol] = [];
          }
          state.priceHistory[priceData.symbol].push(priceData);
          
          // Keep only last 100 entries
          if (state.priceHistory[priceData.symbol].length > 100) {
            state.priceHistory[priceData.symbol] = state.priceHistory[priceData.symbol].slice(-100);
          }
          break;
          
        case 'portfolio_updates':
          state.portfolioData = data as PortfolioUpdate;
          break;
          
        case 'strategy_signals':
          const signal = data as StrategySignal;
          state.latestSignals.unshift(signal); // Add to beginning
          
          // Keep only last 20 signals
          if (state.latestSignals.length > 20) {
            state.latestSignals = state.latestSignals.slice(0, 20);
          }
          
          // Update signal history
          state.signalHistory.unshift(signal);
          if (state.signalHistory.length > 100) {
            state.signalHistory = state.signalHistory.slice(0, 100);
          }
          break;
          
        case 'ml_predictions':
          const prediction = data as MLPredictionUpdate;
          state.mlPredictions[prediction.symbol] = prediction;
          break;
      }
    },
    
    subscribe: (state, action: PayloadAction<string[]>) => {
      action.payload.forEach(channel => {
        if (!state.subscriptions.includes(channel)) {
          state.subscriptions.push(channel);
        }
      });
    },
    
    unsubscribe: (state, action: PayloadAction<string[]>) => {
      action.payload.forEach(channel => {
        state.subscriptions = state.subscriptions.filter(sub => sub !== channel);
      });
    },
    
    clearData: (state) => {
      state.marketPrices = {};
      state.portfolioData = null;
      state.latestSignals = [];
      state.mlPredictions = {};
      state.priceHistory = {};
      state.signalHistory = [];
    },
    
    setError: (state, action: PayloadAction<string>) => {
      state.error = action.payload;
    },
    
    clearError: (state) => {
      state.error = null;
    },
    
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    }
  }
});

export const {
  setConnectionStatus,
  updateStreamingData,
  subscribe,
  unsubscribe,
  clearData,
  setError,
  clearError,
  setLoading
} = streamingSlice.actions;

export default streamingSlice.reducer;

// Selectors
export const selectConnectionStatus = (state: { streaming: StreamingState }) => state.streaming.connection;
export const selectMarketPrices = (state: { streaming: StreamingState }) => state.streaming.marketPrices;
export const selectPortfolioData = (state: { streaming: StreamingState }) => state.streaming.portfolioData;
export const selectLatestSignals = (state: { streaming: StreamingState }) => state.streaming.latestSignals;
export const selectMLPredictions = (state: { streaming: StreamingState }) => state.streaming.mlPredictions;
export const selectPriceHistory = (state: { streaming: StreamingState }) => state.streaming.priceHistory;
export const selectSignalHistory = (state: { streaming: StreamingState }) => state.streaming.signalHistory;
export const selectStreamingError = (state: { streaming: StreamingState }) => state.streaming.error;
export const selectIsLoading = (state: { streaming: StreamingState }) => state.streaming.isLoading;
