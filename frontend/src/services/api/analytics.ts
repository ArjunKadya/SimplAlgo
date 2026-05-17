/**
 * Analytics API Service
 * Provides access to performance analytics and insights
 */

import { apiClient, unwrapApiResponse } from './client';

// ================================
// TYPE DEFINITIONS
// ================================

export interface PortfolioAnalytics {
  total_value: number;
  day_pnl: number;
  day_pnl_percent: number;
  unrealized_pnl: number;
  realized_pnl: number;
  positions_count: number;
  winning_positions: number;
  losing_positions: number;
  win_rate: number;
  avg_holding_period: number;
  max_drawdown: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  calmar_ratio: number;
  var_95: number;
  beta: number;
  alpha: number;
}

export interface StrategyComparison {
  strategies: Array<{
    name: string;
    total_signals: number;
    success_rate: number;
    avg_confidence: number;
    total_pnl: number;
    avg_pnl_per_trade: number;
    max_drawdown: number;
    sharpe_ratio: number;
    win_rate: number;
    avg_holding_period: number;
    recent_performance: number;
    risk_score: number;
    reliability_score: number;
  }>;
  comparison_metrics: {
    best_performer: string;
    most_consistent: string;
    lowest_risk: string;
    highest_sharpe: string;
  };
}

export interface RiskAnalytics {
  portfolio_risk: {
    total_var: number;
    component_var: Record<string, number>;
    concentration_risk: number;
    correlation_risk: number;
    liquidity_risk: number;
  };
  position_risks: Array<{
    symbol: string;
    position_size: number;
    var_contribution: number;
    beta: number;
    volatility: number;
    risk_score: number;
  }>;
  risk_limits: {
    daily_var_limit: number;
    max_position_size: number;
    max_correlation: number;
    current_utilization: number;
  };
}

export interface MarketAnalytics {
  market_overview: {
    trend_direction: 'BULLISH' | 'BEARISH' | 'SIDEWAYS';
    trend_strength: number;
    volatility_regime: 'LOW' | 'MEDIUM' | 'HIGH';
    market_regime: string;
    sentiment_score: number;
  };
  sector_performance: Array<{
    sector: string;
    performance: number;
    relative_strength: number;
    momentum_score: number;
  }>;
  correlations: Record<string, Record<string, number>>;
  volatility_surface: Array<{
    strike: number;
    expiry: string;
    implied_vol: number;
    historical_vol: number;
    vol_smile: number;
  }>;
}

export interface PerformanceChart {
  equity_curve: Array<{
    date: string;
    portfolio_value: number;
    benchmark_value: number;
    drawdown: number;
  }>;
  monthly_returns: Array<{
    month: string;
    return_pct: number;
    benchmark_return_pct: number;
  }>;
  rolling_metrics: Array<{
    date: string;
    sharpe_ratio: number;
    max_drawdown: number;
    win_rate: number;
  }>;
}

// ================================
// ANALYTICS API CLASS
// ================================

export class AnalyticsApi {
  /**
   * Get comprehensive portfolio analytics
   */
  async getPortfolioAnalytics(): Promise<PortfolioAnalytics> {
    const response = await apiClient.get<PortfolioAnalytics>('/analytics/portfolio');
    return unwrapApiResponse(response);
  }

  /**
   * Get strategy comparison analytics
   */
  async getStrategyComparison(
    timeframe: 'week' | 'month' | 'quarter' | 'year' = 'month'
  ): Promise<StrategyComparison> {
    const response = await apiClient.get<StrategyComparison>(
      `/analytics/strategies/comparison?timeframe=${timeframe}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get risk analytics
   */
  async getRiskAnalytics(): Promise<RiskAnalytics> {
    const response = await apiClient.get<RiskAnalytics>('/analytics/risk');
    return unwrapApiResponse(response);
  }

  /**
   * Get market analytics
   */
  async getMarketAnalytics(): Promise<MarketAnalytics> {
    const response = await apiClient.get<MarketAnalytics>('/analytics/market');
    return unwrapApiResponse(response);
  }

  /**
   * Get performance chart data
   */
  async getPerformanceChart(
    period: 'month' | 'quarter' | 'year' = 'month'
  ): Promise<PerformanceChart> {
    const response = await apiClient.get<PerformanceChart>(
      `/analytics/performance/chart?period=${period}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get strategy attribution analysis
   */
  async getStrategyAttribution(
    dateFrom?: string,
    dateTo?: string
  ): Promise<Array<{
    strategy: string;
    contribution: number;
    active_return: number;
    tracking_error: number;
    information_ratio: number;
  }>> {
    const params = new URLSearchParams();
    if (dateFrom) params.append('date_from', dateFrom);
    if (dateTo) params.append('date_to', dateTo);

    const response = await apiClient.get<Array<{
      strategy: string;
      contribution: number;
      active_return: number;
      tracking_error: number;
      information_ratio: number;
    }>>(
      `/analytics/attribution?${params.toString()}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get factor exposure analysis
   */
  async getFactorExposure(): Promise<Array<{
    factor: string;
    exposure: number;
    contribution: number;
    risk_contribution: number;
  }>> {
    const response = await apiClient.get<Array<{
      factor: string;
      exposure: number;
      contribution: number;
      risk_contribution: number;
    }>>('/analytics/factors');
    return unwrapApiResponse(response);
  }

  /**
   * Get stress testing results
   */
  async getStressTest(
    scenarios?: string[]
  ): Promise<Array<{
    scenario: string;
    portfolio_impact: number;
    var_impact: number;
    position_impacts: Array<{
      symbol: string;
      impact: number;
    }>;
  }>> {
    const body = scenarios ? { scenarios } : {};
    const response = await apiClient.post<Array<{
      scenario: string;
      portfolio_impact: number;
      var_impact: number;
      position_impacts: Array<{
        symbol: string;
        impact: number;
      }>;
    }>>('/analytics/stress-test', body);
    return unwrapApiResponse(response);
  }

  /**
   * Get backtesting results
   */
  async getBacktestResults(
    strategyName: string,
    dateFrom: string,
    dateTo: string,
    parameters?: Record<string, any>
  ): Promise<{
    strategy: string;
    period: { start: string; end: string };
    performance: {
      total_return: number;
      annualized_return: number;
      volatility: number;
      sharpe_ratio: number;
      max_drawdown: number;
      win_rate: number;
      profit_factor: number;
    };
    trades: Array<{
      entry_date: string;
      exit_date: string;
      symbol: string;
      side: 'BUY' | 'SELL';
      quantity: number;
      entry_price: number;
      exit_price: number;
      pnl: number;
      pnl_pct: number;
    }>;
    equity_curve: Array<{
      date: string;
      value: number;
      drawdown: number;
    }>;
  }> {
    const response = await apiClient.post<{
      strategy: string;
      period: { start: string; end: string };
      performance: {
        total_return: number;
        annualized_return: number;
        volatility: number;
        sharpe_ratio: number;
        max_drawdown: number;
        win_rate: number;
        profit_factor: number;
      };
      trades: Array<{
        entry_date: string;
        exit_date: string;
        symbol: string;
        side: 'BUY' | 'SELL';
        quantity: number;
        entry_price: number;
        exit_price: number;
        pnl: number;
        pnl_pct: number;
      }>;
      equity_curve: Array<{
        date: string;
        value: number;
        drawdown: number;
      }>;
    }>(
      `/analytics/backtest/${strategyName}`,
      {
        date_from: dateFrom,
        date_to: dateTo,
        parameters: parameters || {}
      }
    );
    return unwrapApiResponse(response);
  }
}

// ================================
// UTILITY FUNCTIONS
// ================================

export function formatPercentage(value: number, decimals: number = 2): string {
  return `${(value * 100).toFixed(decimals)}%`;
}

export function formatCurrency(value: number, decimals: number = 2): string {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(value);
}

export function getRiskColor(riskScore: number): string {
  if (riskScore <= 0.3) return 'text-green-500';
  if (riskScore <= 0.7) return 'text-yellow-500';
  return 'text-red-500';
}

export function getPerformanceColor(performance: number): string {
  if (performance > 0) return 'text-green-500';
  if (performance < 0) return 'text-red-500';
  return 'text-gray-500';
}

export function calculateInformationRatio(
  activeReturn: number,
  trackingError: number
): number {
  return trackingError !== 0 ? activeReturn / trackingError : 0;
}

export function calculateSortinoRatio(
  returns: number[],
  targetReturn: number = 0
): number {
  if (returns.length === 0) return 0;
  
  const avgReturn = returns.reduce((sum, ret) => sum + ret, 0) / returns.length;
  const downsideReturns = returns.filter(ret => ret < targetReturn);
  
  if (downsideReturns.length === 0) return Infinity;
  
  const downsideVariance = downsideReturns.reduce(
    (sum, ret) => sum + Math.pow(ret - targetReturn, 2),
    0
  ) / downsideReturns.length;
  
  const downsideDeviation = Math.sqrt(downsideVariance);
  
  return downsideDeviation !== 0 ? (avgReturn - targetReturn) / downsideDeviation : 0;
}

export function calculateMaxDrawdown(equityCurve: number[]): number {
  let maxDrawdown = 0;
  let peak = equityCurve[0];
  
  for (const value of equityCurve) {
    if (value > peak) {
      peak = value;
    }
    const drawdown = (peak - value) / peak;
    if (drawdown > maxDrawdown) {
      maxDrawdown = drawdown;
    }
  }
  
  return maxDrawdown;
}

// ================================
// SINGLETON INSTANCE
// ================================

export const analyticsApi = new AnalyticsApi();
export default analyticsApi;
