// Enhanced API Services for SimplAlgo Platform
// Connects to new Kite Connect v3 enhanced features

const API_BASE_URL = '/api';

// ============================================================================
// Historical Data Service
// ============================================================================

export interface HistoricalCandle {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  oi?: number;
}

export interface HistoricalDataResponse {
  instrument_token: string;
  interval: string;
  continuous: boolean;
  oi_enabled: boolean;
  from_date: string;
  to_date: string;
  candles: HistoricalCandle[];
  data_source: string;
  timestamp: string;
}

export const getHistoricalData = async (
  instrumentToken: string,
  interval: string = '15minute',
  days: number = 30,
  continuous: boolean = false,
  oi: boolean = true
): Promise<HistoricalDataResponse> => {
  const response = await fetch(
    `${API_BASE_URL}/historical-data/${instrumentToken}?interval=${interval}&days=${days}&continuous=${continuous}&oi=${oi}`
  );
  
  if (!response.ok) {
    throw new Error(`Historical data fetch failed: ${response.statusText}`);
  }
  
  // Check if response is actually JSON
  const contentType = response.headers.get('content-type');
  if (!contentType || !contentType.includes('application/json')) {
    const text = await response.text();
    console.error('Expected JSON but received:', contentType, text);
    throw new Error(`Expected JSON response but received ${contentType}`);
  }
  
  const data = await response.json();
  
  // Validate data structure
  if (!data || typeof data !== 'object') {
    throw new Error('Invalid response data structure');
  }
  
  return data;
};

// ============================================================================
// Instruments Search Service
// ============================================================================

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
  instrument_type: string;
  segment: string;
  exchange: string;
}

export interface InstrumentsSearchResponse {
  instruments: Instrument[];
  query: string;
  filters: {
    exchange?: string;
    instrument_type?: string;
    limit: number;
  };
  results_count: number;
  data_source: string;
  timestamp: string;
}

export const searchInstruments = async (
  query: string,
  exchange?: string,
  instrumentType?: string,
  limit: number = 50
): Promise<InstrumentsSearchResponse> => {
  const params = new URLSearchParams({
    query,
    limit: limit.toString()
  });
  
  if (exchange) params.append('exchange', exchange);
  if (instrumentType) params.append('instrument_type', instrumentType);
  
  const response = await fetch(`${API_BASE_URL}/instruments/search?${params}`);
  
  if (!response.ok) {
    throw new Error(`Instruments search failed: ${response.statusText}`);
  }
  
  return response.json();
};

// ============================================================================
// Options Chain Service
// ============================================================================

export interface OptionContract {
  instrument_token: string;
  tradingsymbol: string;
  strike: number;
  expiry: string;
  instrument_type: 'CE' | 'PE';
  last_price: number;
  exchange: string;
}

export interface OptionsChainStrike {
  strike: number;
  expiry: string;
  CE?: OptionContract;
  PE?: OptionContract;
}

export interface OptionsChainResponse {
  underlying: string;
  expiry_filter?: string;
  options_chain: OptionsChainStrike[];
  total_strikes: number;
  data_source: string;
  timestamp: string;
}

export const getOptionsChain = async (
  underlying: string,
  expiry?: string
): Promise<OptionsChainResponse> => {
  const params = new URLSearchParams();
  if (expiry) params.append('expiry', expiry);
  
  const response = await fetch(
    `${API_BASE_URL}/instruments/options-chain/${underlying}${params.toString() ? '?' + params : ''}`
  );
  
  if (!response.ok) {
    throw new Error(`Options chain fetch failed: ${response.statusText}`);
  }
  
  return response.json();
};

// ============================================================================
// GTT Orders Service
// ============================================================================

export interface GTTOrder {
  id?: string;
  type: 'single' | 'two-leg';
  status?: string;
  created_at?: string;
  updated_at?: string;
  expires_at?: string;
  condition: {
    exchange: string;
    tradingsymbol: string;
    trigger_values: number[];
    last_price: number;
  };
  orders: Array<{
    exchange: string;
    tradingsymbol: string;
    transaction_type: 'BUY' | 'SELL';
    quantity: number;
    order_type: 'LIMIT' | 'MARKET';
    product: 'CNC' | 'MIS' | 'NRML';
    price?: number;
  }>;
}

export interface GTTOrdersResponse {
  gtt_orders: GTTOrder[];
  total_count: number;
  data_source: string;
  message?: string;
  timestamp: string;
}

export const getGTTOrders = async (): Promise<GTTOrdersResponse> => {
  const response = await fetch(`${API_BASE_URL}/gtt-orders`);
  
  if (!response.ok) {
    throw new Error(`GTT orders fetch failed: ${response.statusText}`);
  }
  
  return response.json();
};

export const placeGTTOrder = async (gttOrder: GTTOrder): Promise<any> => {
  const response = await fetch(`${API_BASE_URL}/gtt-orders`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(gttOrder),
  });
  
  if (!response.ok) {
    throw new Error(`GTT order placement failed: ${response.statusText}`);
  }
  
  return response.json();
};

// ============================================================================
// Alerts Service
// ============================================================================

export interface Alert {
  uuid?: string;
  name: string;
  type: 'simple' | 'ato';
  status?: 'enabled' | 'disabled' | 'deleted';
  lhs_exchange: string;
  lhs_tradingsymbol: string;
  lhs_attribute: string;
  operator: '<=' | '>=' | '<' | '>' | '==';
  rhs_constant: number;
  basket?: {
    name: string;
    type: string;
    items: Array<{
      type: string;
      tradingsymbol: string;
      exchange: string;
      params: any;
    }>;
  };
  alert_count?: number;
  created_at?: string;
  updated_at?: string;
}

export interface AlertsResponse {
  alerts: Alert[];
  pagination?: {
    page: number;
    page_size: number;
    total_count: number;
    total_pages: number;
  };
  filters?: {
    status?: string;
  };
  message?: string;
  data_source: string;
  timestamp: string;
}

export const getAlerts = async (
  status?: string,
  page: number = 1,
  pageSize: number = 50
): Promise<AlertsResponse> => {
  const params = new URLSearchParams({
    page: page.toString(),
    page_size: pageSize.toString()
  });
  
  if (status) params.append('status', status);
  
  const response = await fetch(`${API_BASE_URL}/alerts?${params}`);
  
  if (!response.ok) {
    throw new Error(`Alerts fetch failed: ${response.statusText}`);
  }
  
  return response.json();
};

export const createAlert = async (alert: Alert): Promise<any> => {
  const response = await fetch(`${API_BASE_URL}/alerts`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(alert),
  });
  
  if (!response.ok) {
    throw new Error(`Alert creation failed: ${response.statusText}`);
  }
  
  return response.json();
};

// ============================================================================
// Streaming Control Service
// ============================================================================

export interface StreamingResponse {
  status: string;
  mode?: string;
  instruments_count?: number;
  message?: string;
  timestamp: string;
}

export const startStreaming = async (
  mode: 'ltp' | 'quote' | 'full' = 'full',
  instruments?: string
): Promise<StreamingResponse> => {
  const params = new URLSearchParams({ mode });
  if (instruments) params.append('instruments', instruments);
  
  const response = await fetch(`${API_BASE_URL}/streaming/start?${params}`);
  
  if (!response.ok) {
    throw new Error(`Streaming start failed: ${response.statusText}`);
  }
  
  return response.json();
};

export const stopStreaming = async (): Promise<StreamingResponse> => {
  const response = await fetch(`${API_BASE_URL}/streaming/stop`);
  
  if (!response.ok) {
    throw new Error(`Streaming stop failed: ${response.statusText}`);
  }
  
  return response.json();
};

// ============================================================================
// Utility Functions
// ============================================================================

export const formatPrice = (price: number): string => {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(price);
};

export const formatChange = (change: number, isPercentage: boolean = false): string => {
  const prefix = change > 0 ? '+' : '';
  const suffix = isPercentage ? '%' : '';
  return `${prefix}${change.toFixed(2)}${suffix}`;
};

export const getChangeColor = (change: number): string => {
  if (change > 0) return 'text-green-500';
  if (change < 0) return 'text-red-500';
  return 'text-gray-500';
};
