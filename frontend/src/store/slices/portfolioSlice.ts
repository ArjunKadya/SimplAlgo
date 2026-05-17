import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface Position {
  tradingsymbol: string;
  instrument_token: string;
  product: string;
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
  sell_quantity: number;
  sell_price: number;
  sell_value: number;
  day_buy_quantity: number;
  day_buy_price: number;
  day_buy_value: number;
  day_sell_quantity: number;
  day_sell_price: number;
  day_sell_value: number;
}

export interface Holding {
  tradingsymbol: string;
  instrument_token: string;
  product: string;
  quantity: number;
  average_price: number;
  last_price: number;
  close_price: number;
  pnl: number;
  day_change: number;
  day_change_percentage: number;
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

interface PortfolioState {
  positions: Position[];
  holdings: Holding[];
  margins: Record<string, Margin>;
  totalPnL: number;
  dayPnL: number;
  totalValue: number;
  isLoading: boolean;
  error: string | null;
  lastUpdated: string | null;
}

const initialState: PortfolioState = {
  positions: [],
  holdings: [],
  margins: {},
  totalPnL: 0,
  dayPnL: 0,
  totalValue: 0,
  isLoading: false,
  error: null,
  lastUpdated: null,
};

export const portfolioSlice = createSlice({
  name: 'portfolio',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    setPositions: (state, action: PayloadAction<Position[]>) => {
      state.positions = action.payload;
      state.lastUpdated = new Date().toISOString();
      
      // Calculate totals
      state.totalPnL = action.payload.reduce((sum, pos) => sum + pos.pnl, 0);
      state.dayPnL = action.payload.reduce((sum, pos) => sum + pos.m2m, 0);
      state.totalValue = action.payload.reduce((sum, pos) => sum + pos.value, 0);
    },
    updatePosition: (state, action: PayloadAction<Position>) => {
      const position = action.payload;
      const index = state.positions.findIndex(
        pos => pos.instrument_token === position.instrument_token
      );
      
      if (index >= 0) {
        state.positions[index] = position;
      } else {
        state.positions.push(position);
      }
      
      // Recalculate totals
      state.totalPnL = state.positions.reduce((sum, pos) => sum + pos.pnl, 0);
      state.dayPnL = state.positions.reduce((sum, pos) => sum + pos.m2m, 0);
      state.totalValue = state.positions.reduce((sum, pos) => sum + pos.value, 0);
      state.lastUpdated = new Date().toISOString();
    },
    setHoldings: (state, action: PayloadAction<Holding[]>) => {
      state.holdings = action.payload;
      state.lastUpdated = new Date().toISOString();
    },
    setMargins: (state, action: PayloadAction<Record<string, Margin>>) => {
      state.margins = action.payload;
      state.lastUpdated = new Date().toISOString();
    },
    clearPortfolio: (state) => {
      state.positions = [];
      state.holdings = [];
      state.margins = {};
      state.totalPnL = 0;
      state.dayPnL = 0;
      state.totalValue = 0;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
});

export const {
  setLoading,
  setError,
  setPositions,
  updatePosition,
  setHoldings,
  setMargins,
  clearPortfolio,
  clearError,
} = portfolioSlice.actions;

// Selectors
export const selectPortfolio = (state: { portfolio: PortfolioState }) => state.portfolio;
export const selectPositions = (state: { portfolio: PortfolioState }) => state.portfolio.positions;
export const selectHoldings = (state: { portfolio: PortfolioState }) => state.portfolio.holdings;
export const selectMargins = (state: { portfolio: PortfolioState }) => state.portfolio.margins;
export const selectTotalPnL = (state: { portfolio: PortfolioState }) => state.portfolio.totalPnL;
export const selectDayPnL = (state: { portfolio: PortfolioState }) => state.portfolio.dayPnL;
export const selectTotalValue = (state: { portfolio: PortfolioState }) => state.portfolio.totalValue;
export const selectPortfolioLoading = (state: { portfolio: PortfolioState }) => state.portfolio.isLoading;
export const selectPortfolioError = (state: { portfolio: PortfolioState }) => state.portfolio.error;

export default portfolioSlice.reducer;
