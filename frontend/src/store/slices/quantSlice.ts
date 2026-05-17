import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface Alpha158Factors {
  instrument_token: string;
  period: number;
  timestamp: string;
  total_factors: number;
  factors: Record<string, number>;
  top_factors: Array<[string, number]>;
}

export interface MLPrediction {
  instrument_token: string;
  model_type: string;
  horizon_days: number;
  timestamp: string;
  predictions: {
    direction: {
      bullish_probability: number;
      bearish_probability: number;
      neutral_probability: number;
      predicted_direction: string;
      confidence: number;
    };
    price_target: {
      upper_bound: number;
      lower_bound: number;
      expected_price: number;
      volatility_forecast: number;
    };
    features_importance: Record<string, number>;
  };
  model_accuracy: number;
}

export interface VolatilityForecast {
  instrument_token: string;
  model: string;
  horizon_days: number;
  timestamp: string;
  current_implied_volatility: number;
  current_realized_volatility: number;
  forecasts: Array<{
    day: number;
    forecasted_volatility: number;
    confidence_upper: number;
    confidence_lower: number;
  }>;
  model_metrics: {
    mae: number;
    rmse: number;
    accuracy: number;
  };
}

export interface MarketRegime {
  instrument_token: string;
  lookback_days: number;
  timestamp: string;
  current_regime: {
    regime: string;
    confidence: number;
    duration_days: number;
    transition_probability: Record<string, number>;
  };
  regime_history: Array<{
    date: string;
    regime: string;
    confidence: number;
    volatility_level: number;
  }>;
  regime_statistics: {
    bullish_percentage: number;
    bearish_percentage: number;
    sideways_percentage: number;
    volatile_percentage: number;
  };
}

export interface BacktestResult {
  strategy_name: string;
  start_date: string;
  end_date: string;
  initial_capital: number;
  timestamp: string;
  results: {
    performance_metrics: {
      total_return_percent: number;
      annual_return_percent: number;
      max_drawdown_percent: number;
      sharpe_ratio: number;
      calmar_ratio: number;
      win_rate_percent: number;
      profit_factor: number;
      total_trades: number;
      average_trade_duration_days: number;
    };
    equity_curve: Array<{
      date: string;
      equity: number;
    }>;
    trade_analysis: {
      winning_trades: number;
      losing_trades: number;
      average_win: number;
      average_loss: number;
      largest_win: number;
      largest_loss: number;
    };
  };
}

interface QuantState {
  alpha158Factors: Record<string, Alpha158Factors>;
  mlPredictions: Record<string, MLPrediction>;
  volatilityForecasts: Record<string, VolatilityForecast>;
  marketRegimes: Record<string, MarketRegime>;
  backtestResults: BacktestResult[];
  isLoading: boolean;
  error: string | null;
  lastUpdated: string | null;
}

const initialState: QuantState = {
  alpha158Factors: {},
  mlPredictions: {},
  volatilityForecasts: {},
  marketRegimes: {},
  backtestResults: [],
  isLoading: false,
  error: null,
  lastUpdated: null,
};

export const quantSlice = createSlice({
  name: 'quant',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    setAlpha158Factors: (state, action: PayloadAction<Alpha158Factors>) => {
      const data = action.payload;
      state.alpha158Factors[data.instrument_token] = data;
      state.lastUpdated = new Date().toISOString();
    },
    setMLPrediction: (state, action: PayloadAction<MLPrediction>) => {
      const data = action.payload;
      state.mlPredictions[data.instrument_token] = data;
      state.lastUpdated = new Date().toISOString();
    },
    setVolatilityForecast: (state, action: PayloadAction<VolatilityForecast>) => {
      const data = action.payload;
      state.volatilityForecasts[data.instrument_token] = data;
      state.lastUpdated = new Date().toISOString();
    },
    setMarketRegime: (state, action: PayloadAction<MarketRegime>) => {
      const data = action.payload;
      state.marketRegimes[data.instrument_token] = data;
      state.lastUpdated = new Date().toISOString();
    },
    addBacktestResult: (state, action: PayloadAction<BacktestResult>) => {
      state.backtestResults.push(action.payload);
      state.lastUpdated = new Date().toISOString();
    },
    clearBacktestResults: (state) => {
      state.backtestResults = [];
    },
    clearError: (state) => {
      state.error = null;
    },
  },
});

export const {
  setLoading,
  setError,
  setAlpha158Factors,
  setMLPrediction,
  setVolatilityForecast,
  setMarketRegime,
  addBacktestResult,
  clearBacktestResults,
  clearError,
} = quantSlice.actions;

// Selectors
export const selectQuant = (state: { quant: QuantState }) => state.quant;
export const selectAlpha158Factors = (state: { quant: QuantState }) => state.quant.alpha158Factors;
export const selectMLPredictions = (state: { quant: QuantState }) => state.quant.mlPredictions;
export const selectVolatilityForecasts = (state: { quant: QuantState }) => state.quant.volatilityForecasts;
export const selectMarketRegimes = (state: { quant: QuantState }) => state.quant.marketRegimes;
export const selectBacktestResults = (state: { quant: QuantState }) => state.quant.backtestResults;
export const selectQuantLoading = (state: { quant: QuantState }) => state.quant.isLoading;
export const selectQuantError = (state: { quant: QuantState }) => state.quant.error;

export default quantSlice.reducer;
