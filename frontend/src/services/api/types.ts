/**
 * Unified API Types - Single Source of Truth
 * Consolidates all API response types across SimplAlgo platform
 */

// ================================
// CORE API TYPES
// ================================

export interface ApiResponse<T> {
  status: 'success' | 'error';
  data: T;
  api_version: string;
  message?: string;
  timestamp?: string;
}

export interface ErrorResponse {
  status: 'error';
  message: string;
  error_type?: string;
  api_version: string;
  details?: any;
}

export interface PaginationMeta {
  page: number;
  per_page: number;
  total: number;
  total_pages: number;
}

// ================================
// AUTHENTICATION TYPES
// ================================

export interface LoginResponse {
  login_url: string;
  message: string;
}

export interface SessionData {
  access_token: string;
  public_token: string;
  user_id: string;
  user_name: string;
  user_shortname: string;
  email: string;
  user_type: string;
  broker: string;
  exchanges: string[];
  products: string[];
  order_types: string[];
  avatar_url?: string;
}

export interface SessionValidation {
  valid: boolean;
  user_id?: string;
  expires_at?: string;
}

// ================================
// MARKET DATA TYPES
// ================================

export interface MarketQuote {
  instrument_token: string;
  symbol: string;
  last_price: number;
  volume: number;
  buy_quantity: number;
  sell_quantity: number;
  ohlc: {
    open: number;
    high: number;
    low: number;
    close: number;
  };
  change: number;
  change_percent: number;
  last_trade_time: string;
  timestamp: string;
  // Enhanced fields for options
  oi?: number;
  oi_day_high?: number;
  oi_day_low?: number;
  bid?: number;
  ask?: number;
  depth?: MarketDepth;
}

export interface MarketDepth {
  buy: DepthItem[];
  sell: DepthItem[];
}

export interface DepthItem {
  quantity: number;
  price: number;
  orders: number;
}

export interface HistoricalData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  oi?: number;
}

// ================================
// INSTRUMENTS & OPTIONS
// ================================

export interface Instrument {
  instrument_token: string;
  exchange_token: string;
  tradingsymbol: string;
  name: string;
  last_price: number;
  expiry?: string;
  strike?: number;
  tick_size: number;
  lot_size: number;
  instrument_type: 'EQ' | 'FUT' | 'CE' | 'PE' | 'CURRENCY';
  segment: 'NSE' | 'BSE' | 'NFO' | 'BFO' | 'CDS' | 'MCX';
  exchange: string;
}

export interface OptionChainItem {
  strike_price: number;
  call?: OptionContract;
  put?: OptionContract;
}

export interface OptionContract {
  instrument_token: string;
  tradingsymbol: string;
  last_price: number;
  change: number;
  change_percent: number;
  volume: number;
  oi: number;
  oi_change: number;
  bid: number;
  ask: number;
  // Greeks
  delta?: number;
  gamma?: number;
  theta?: number;
  vega?: number;
  rho?: number;
  iv?: number; // Implied Volatility
}

// ================================
// TRADING & ORDERS
// ================================

export interface OrderRequest {
  tradingsymbol: string;
  exchange: string;
  transaction_type: 'BUY' | 'SELL';
  order_type: 'MARKET' | 'LIMIT' | 'SL' | 'SL-M';
  quantity: number;
  price?: number;
  trigger_price?: number;
  product: 'CNC' | 'MIS' | 'NRML';
  validity: 'DAY' | 'IOC';
  disclosed_quantity?: number;
  squareoff?: number;
  stoploss?: number;
  tag?: string;
}

export interface Order {
  order_id: string;
  parent_order_id?: string;
  exchange_order_id?: string;
  placed_by: string;
  variety: string;
  status: 'OPEN' | 'COMPLETE' | 'CANCELLED' | 'REJECTED' | 'TRIGGER PENDING';
  status_message?: string;
  order_timestamp: string;
  exchange_timestamp?: string;
  tradingsymbol: string;
  exchange: string;
  instrument_token: string;
  transaction_type: 'BUY' | 'SELL';
  order_type: 'MARKET' | 'LIMIT' | 'SL' | 'SL-M';
  product: 'CNC' | 'MIS' | 'NRML';
  validity: 'DAY' | 'IOC';
  price: number;
  quantity: number;
  trigger_price: number;
  average_price: number;
  pending_quantity: number;
  filled_quantity: number;
  disclosed_quantity: number;
  market_protection: number;
  meta: any;
  tag?: string;
}

export interface Position {
  tradingsymbol: string;
  exchange: string;
  instrument_token: string;
  product: 'CNC' | 'MIS' | 'NRML';
  quantity: number;
  overnight_quantity: number;
  multiplier: number;
  average_price: number;
  close_price: number;
  last_price: number;
  value: number;
  pnl: number;
  m2m: number;
  unrealised: number;
  realised: number;
  buy_quantity: number;
  buy_price: number;
  buy_value: number;
  buy_m2m: number;
  sell_quantity: number;
  sell_price: number;
  sell_value: number;
  sell_m2m: number;
  day_buy_quantity: number;
  day_buy_price: number;
  day_buy_value: number;
  day_sell_quantity: number;
  day_sell_price: number;
  day_sell_value: number;
}

// ================================
// PORTFOLIO & P&L
// ================================

export interface Holding {
  tradingsymbol: string;
  exchange: string;
  instrument_token: string;
  isin: string;
  product: string;
  price: number;
  quantity: number;
  used_quantity: number;
  t1_quantity: number;
  realised_quantity: number;
  authorised_quantity: number;
  authorised_date: string;
  opening_quantity: number;
  collateral_quantity: number;
  collateral_type: string;
  discrepancy: boolean;
  average_price: number;
  last_price: number;
  close_price: number;
  pnl: number;
  day_change: number;
  day_change_percentage: number;
}

export interface PortfolioSummary {
  equity: {
    enabled: boolean;
    net: number;
    available: {
      adhoc_margin: number;
      cash: number;
      opening_balance: number;
      live_balance: number;
      collateral: number;
      intraday_payin: number;
    };
    utilised: {
      debits: number;
      exposure: number;
      m2m_realised: number;
      m2m_unrealised: number;
      option_premium: number;
      payout: number;
      span: number;
      holding_sales: number;
      turnover: number;
      liquid_collateral: number;
      stock_collateral: number;
    };
  };
  commodity: {
    enabled: boolean;
    net: number;
    available: any;
    utilised: any;
  };
}

// ================================
// QUANTITATIVE ANALYTICS TYPES
// ================================

export interface Alpha158Factor {
  factor_name: string;
  value: number;
  rank: number;
  percentile: number;
  category: string;
  description: string;
}

export interface Alpha158Response {
  instrument_token: string;
  symbol: string;
  timestamp: string;
  total_factors: number;
  top_factors: Alpha158Factor[];
  factor_categories: {
    price: Alpha158Factor[];
    volume: Alpha158Factor[];
    technical: Alpha158Factor[];
    cross_sectional: Alpha158Factor[];
  };
  overall_score: number;
  signal_strength: number;
  features?: Record<string, number>;
  feature_importance?: Record<string, number>;
}

export interface MLPrediction {
  timestamp: string;
  instrument_token: string;
  model_type: 'ensemble' | 'lstm' | 'transformer' | 'lightgbm';
  predicted_price: number;
  confidence: number;
  direction: 'UP' | 'DOWN';
  magnitude: number;
  features_used: string[];
  predictions?: {
    direction: {
      bullish_probability: number;
      bearish_probability: number;
      neutral_probability: number;
      predicted_direction: 'BULLISH' | 'BEARISH' | 'NEUTRAL';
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
  model_accuracy?: number;
}

export interface VolatilityResponse {
  instrument_token: string;
  model: 'garch' | 'arch' | 'egarch';
  timestamp: string;
  current_volatility: number;
  predicted_volatility: number[];
  volatility_regime: 'high' | 'low';
  confidence_intervals: {
    lower: number[];
    upper: number[];
  };
}

export interface MarketRegimeResponse {
  instrument_token: string;
  timestamp: string;
  current_regime: 'bull' | 'bear' | 'sideways' | 'volatile';
  regime_probability: number;
  regime_duration: number;
  transition_probabilities: {
    bull: number;
    bear: number;
    sideways: number;
    volatile: number;
  };
  historical_regimes: Array<{
    date: string;
    regime: 'bull' | 'bear' | 'sideways' | 'volatile';
    probability: number;
  }>;
}

export interface VolatilityForecast {
  instrument_token: string;
  model: string;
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
  timestamp: string;
}

export interface MarketRegime {
  instrument_token: string;
  current_regime: {
    regime: 'BULLISH' | 'BEARISH' | 'SIDEWAYS' | 'HIGH_VOLATILITY';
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
  regime_statistics: Record<string, number>;
  timestamp: string;
}

// ================================
// WEBSOCKET TYPES
// ================================

export interface WebSocketMessage {
  type: 'quote' | 'order_update' | 'position_update' | 'error';
  data: any;
  timestamp: string;
}

export interface SubscriptionRequest {
  mode: 'ltp' | 'quote' | 'full';
  tokens: string[];
}

// ================================
// API REQUEST TYPES
// ================================

export interface QuoteRequest {
  instruments: string[];
}

export interface HistoricalRequest {
  instrument_token: string;
  from: string;
  to: string;
  interval: '5minute' | '15minute' | '1hour' | 'day';
  continuous?: boolean;
  oi?: boolean;
}

export interface OptionChainRequest {
  tradingsymbol: string;
  expiry?: string;
}

export interface Alpha158Request {
  instrument_token: string;
  period: number;
}

export interface MLPredictionRequest {
  instrument_token: string;
  model_type: 'ensemble' | 'lstm' | 'transformer' | 'lightgbm';
  horizon: number;
}

export interface VolatilityRequest {
  instrument_token: string;
  model: 'garch' | 'arch' | 'egarch';
  horizon: number;
}

export interface MarketRegimeRequest {
  instrument_token: string;
  lookback: number;
}

// ================================
// ADDITIONAL TRADING TYPES
// ================================

export interface OrderModifyRequest {
  order_type?: 'MARKET' | 'LIMIT' | 'SL' | 'SL-M';
  quantity?: number;
  disclosed_quantity?: number;
  price?: number;
  trigger_price?: number;
  validity?: 'DAY' | 'IOC' | 'TTL';
  validity_ttl?: number;
  parent_order_id?: string;
}

export interface Trade {
  trade_id: string;
  order_id: string;
  exchange: string;
  tradingsymbol: string;
  instrument_token: number;
  transaction_type: 'BUY' | 'SELL';
  product: 'CNC' | 'MIS' | 'NRML' | 'CO' | 'BO';
  quantity: number;
  price: number;
  trade_timestamp: string;
  exchange_timestamp: string;
  fill_timestamp?: string;
}

export interface OrderBook {
  pending: Order[];
  completed: Order[];
  cancelled: Order[];
}

export interface Portfolio {
  total_pnl: number;
  total_value: number;
  total_investment: number;
  day_pnl: number;
  positions: Position[];
  holdings: Holding[];
}

export interface Margin {
  enabled: boolean;
  net: number;
  available: {
    adhoc_margin: number;
    cash: number;
    opening_balance: number;
    live_balance: number;
    collateral: number;
    intraday_payin: number;
  };
  utilised: {
    debits: number;
    exposure: number;
    m2m_realised: number;
    m2m_unrealised: number;
    option_premium: number;
    payout: number;
    span: number;
    holding_sales: number;
    turnover: number;
    liquid_collateral: number;
    stock_collateral: number;
  };
}

export interface GTTOrder {
  id: string;
  user_id: string;
  parent_trigger?: string;
  type: 'single' | 'two-leg' | 'three-leg';
  created_at: string;
  updated_at: string;
  expires_at: string;
  status: 'active' | 'triggered' | 'disabled' | 'expired' | 'cancelled' | 'rejected';
  condition: {
    exchange: string;
    tradingsymbol: string;
    trigger_values: number[];
    last_price: number;
    instrument_token: number;
  };
  orders: {
    exchange: string;
    tradingsymbol: string;
    transaction_type: 'BUY' | 'SELL';
    order_type: 'MARKET' | 'LIMIT';
    product: 'CNC' | 'MIS' | 'NRML';
    quantity: number;
    price?: number;
    result?: {
      account_id: string;
      exchange: string;
      tradingsymbol: string;
      order_result: {
        order_id: string;
        rejection_reason?: string;
      };
    };
  }[];
  meta?: Record<string, any>;
}

export interface GTTRequest {
  type: 'single' | 'two-leg' | 'three-leg';
  condition: {
    exchange: string;
    tradingsymbol: string;
    trigger_values: number[];
    last_price: number;
    instrument_token: number;
  };
  orders: {
    exchange: string;
    tradingsymbol: string;
    transaction_type: 'BUY' | 'SELL';
    order_type: 'MARKET' | 'LIMIT';
    product: 'CNC' | 'MIS' | 'NRML';
    quantity: number;
    price?: number;
  }[];
}

// ================================
// AUTHENTICATION TYPES
// ================================

export interface AuthResponse {
  access_token: string;
  refresh_token?: string;
  user_id: string;
  user_type: string;
  user_shortname: string;
  avatar_url?: string;
  broker: string;
  exchanges: string[];
  products: string[];
  order_types: string[];
  api_key: string;
  login_time: string;
}

export interface UserProfile {
  user_id: string;
  user_type: string;
  email: string;
  user_name: string;
  user_shortname: string;
  avatar_url?: string;
  broker: string;
  exchanges: string[];
  products: string[];
  order_types: string[];
  meta: {
    demat_consent: string;
  };
}

export interface Session {
  user_id: string;
  user_type: string;
  api_key: string;
  access_token: string;
  refresh_token?: string;
  login_time: string;
  public_token: string;
  enctoken: string;
  silo: string;
}

export interface LoginRequest {
  user_id: string;
  password: string;
  twofa?: string;
}

export interface TokenRequest {
  api_key: string;
  request_token: string;
  checksum: string;
}

// ================================
// QUANTITATIVE RESPONSE TYPES
// ================================

export interface VolatilityResponse {
  instrument_token: string;
  model: 'garch' | 'arch' | 'egarch';
  timestamp: string;
  current_volatility: number;
  predicted_volatility: number[];
  volatility_regime: 'high' | 'low';
  confidence_intervals: {
    lower: number[];
    upper: number[];
  };
}

export interface MarketRegimeResponse {
  instrument_token: string;
  timestamp: string;
  current_regime: 'bull' | 'bear' | 'sideways' | 'volatile';
  regime_probability: number;
  regime_duration: number;
  transition_probabilities: {
    bull: number;
    bear: number;
    sideways: number;
    volatile: number;
  };
  historical_regimes: Array<{
    date: string;
    regime: 'bull' | 'bear' | 'sideways' | 'volatile';
    probability: number;
  }>;
}

// ================================
// STRATEGY & PERFORMANCE TYPES
// ================================

export interface StrategyPerformance {
  strategy_id: string;
  strategy_name: string;
  active: boolean;
  total_signals: number;
  successful_signals: number;
  win_rate: number;
  avg_profit: number;
  max_drawdown: number;
  current_positions: number;
  last_signal: string;
  sharpe_ratio: number;
  allocated_capital: number;
  daily_pnl: number;
  total_return: number;
  created_at: string;
  updated_at: string;
}
