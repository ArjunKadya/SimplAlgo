/**
 * Signal Storage & Analytics API Service
 * Provides access to historical signals and analytics
 */

import { apiClient, unwrapApiResponse } from './client';

// ================================
// TYPE DEFINITIONS
// ================================

export interface StoredSignal {
  id: string;
  strategy_name: string;
  symbol: string;
  action: 'BUY' | 'SELL' | 'WAIT';
  confidence: number;
  strength: string;
  position_size: number;
  target_price?: number;
  stop_loss?: number;
  reasoning: string;
  metadata: Record<string, any>;
  created_at: string;
  expires_at?: string;
  status: 'ACTIVE' | 'EXPIRED' | 'EXECUTED';
  performance?: {
    entry_price?: number;
    exit_price?: number;
    pnl?: number;
    pnl_percent?: number;
    holding_period?: number;
    executed_at?: string;
  };
}

export interface SignalSummary {
  total_signals: number;
  active_signals: number;
  strategies_count: number;
  avg_confidence: number;
  success_rate?: number;
  total_pnl?: number;
  best_strategy?: string;
  recent_activity: Array<{
    timestamp: string;
    strategy: string;
    action: string;
    symbol: string;
  }>;
}

export interface StrategyPerformance {
  strategy_name: string;
  total_signals: number;
  success_rate: number;
  avg_confidence: number;
  total_pnl: number;
  avg_holding_period: number;
  win_rate: number;
  loss_rate: number;
  max_drawdown: number;
  sharpe_ratio?: number;
  recent_signals: StoredSignal[];
}

export interface SignalAnalytics {
  signal_id: string;
  performance_metrics: {
    execution_time: number;
    market_impact: number;
    slippage: number;
    fill_rate: number;
  };
  market_context: {
    volatility: number;
    trend_strength: number;
    market_regime: string;
    liquidity_score: number;
  };
  risk_metrics: {
    value_at_risk: number;
    max_loss: number;
    risk_reward_ratio: number;
    correlation_impact: number;
  };
}

// ================================
// SIGNALS API CLASS
// ================================

export class SignalsApi {
  /**
   * Get signal summary statistics
   */
  async getSignalSummary(): Promise<SignalSummary> {
    const response = await apiClient.get<SignalSummary>('/signals/summary');
    return unwrapApiResponse(response);
  }

  /**
   * Get signals by strategy
   */
  async getStrategySignals(
    strategyName: string,
    symbol?: string,
    limit: number = 50,
    status?: 'ACTIVE' | 'EXPIRED' | 'EXECUTED'
  ): Promise<StoredSignal[]> {
    const params = new URLSearchParams({
      strategy: strategyName,
      limit: limit.toString(),
    });
    
    if (symbol) params.append('symbol', symbol);
    if (status) params.append('status', status);

    const response = await apiClient.get<StoredSignal[]>(
      `/signals/strategy?${params.toString()}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get active signals across all strategies
   */
  async getActiveSignals(limit: number = 50): Promise<StoredSignal[]> {
    const response = await apiClient.get<StoredSignal[]>(
      `/signals/active?limit=${limit}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get strategy performance analytics
   */
  async getStrategyPerformance(strategyName: string): Promise<StrategyPerformance> {
    const response = await apiClient.get<StrategyPerformance>(
      `/signals/strategy/${strategyName}/performance`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get all strategies performance summary
   */
  async getAllStrategiesPerformance(): Promise<StrategyPerformance[]> {
    const response = await apiClient.get<StrategyPerformance[]>('/signals/strategies/performance');
    return unwrapApiResponse(response);
  }

  /**
   * Get detailed analytics for a specific signal
   */
  async getSignalAnalytics(signalId: string): Promise<SignalAnalytics> {
    const response = await apiClient.get<SignalAnalytics>(`/signals/${signalId}/analytics`);
    return unwrapApiResponse(response);
  }

  /**
   * Get signal execution history
   */
  async getSignalHistory(
    symbol?: string,
    strategyName?: string,
    dateFrom?: string,
    dateTo?: string,
    page: number = 1,
    perPage: number = 20
  ): Promise<{
    signals: StoredSignal[];
    total: number;
    page: number;
    per_page: number;
    total_pages: number;
  }> {
    const params = new URLSearchParams({
      page: page.toString(),
      per_page: perPage.toString(),
    });
    
    if (symbol) params.append('symbol', symbol);
    if (strategyName) params.append('strategy', strategyName);
    if (dateFrom) params.append('date_from', dateFrom);
    if (dateTo) params.append('date_to', dateTo);

    const response = await apiClient.get<{
      signals: StoredSignal[];
      total: number;
      page: number;
      per_page: number;
      total_pages: number;
    }>(
      `/signals/history?${params.toString()}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Update signal status (for tracking execution)
   */
  async updateSignalStatus(
    signalId: string,
    status: 'EXECUTED' | 'EXPIRED',
    executionData?: {
      entry_price?: number;
      exit_price?: number;
      quantity?: number;
      executed_at?: string;
    }
  ): Promise<StoredSignal> {
    const response = await apiClient.patch<StoredSignal>(
      `/signals/${signalId}/status`,
      { status, ...executionData }
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get signal performance over time
   */
  async getSignalPerformanceChart(
    strategyName?: string,
    symbol?: string,
    period: 'day' | 'week' | 'month' | 'year' = 'month'
  ): Promise<Array<{
    date: string;
    cumulative_pnl: number;
    signal_count: number;
    success_rate: number;
  }>> {
    const params = new URLSearchParams({ period });
    if (strategyName) params.append('strategy', strategyName);
    if (symbol) params.append('symbol', symbol);

    const response = await apiClient.get<Array<{
      date: string;
      cumulative_pnl: number;
      signal_count: number;
      success_rate: number;
    }>>(
      `/signals/performance/chart?${params.toString()}`
    );
    return unwrapApiResponse(response);
  }
}

// ================================
// UTILITY FUNCTIONS
// ================================

export function calculateSignalROI(signal: StoredSignal): number | null {
  if (!signal.performance?.entry_price || !signal.performance?.exit_price) {
    return null;
  }
  
  const { entry_price, exit_price } = signal.performance;
  return ((exit_price - entry_price) / entry_price) * 100;
}

export function getSignalStatusColor(status: string): string {
  switch (status) {
    case 'ACTIVE': return 'text-blue-500';
    case 'EXECUTED': return 'text-green-500';
    case 'EXPIRED': return 'text-gray-500';
    default: return 'text-gray-400';
  }
}

export function formatHoldingPeriod(minutes: number): string {
  if (minutes < 60) return `${minutes}m`;
  if (minutes < 1440) return `${Math.round(minutes / 60)}h`;
  return `${Math.round(minutes / 1440)}d`;
}

export function getPerformanceGrade(successRate: number): string {
  if (successRate >= 0.8) return 'A';
  if (successRate >= 0.7) return 'B';
  if (successRate >= 0.6) return 'C';
  if (successRate >= 0.5) return 'D';
  return 'F';
}

export function calculateSharpeRatio(
  returns: number[],
  riskFreeRate: number = 0.02
): number {
  if (returns.length === 0) return 0;
  
  const avgReturn = returns.reduce((sum, ret) => sum + ret, 0) / returns.length;
  const variance = returns.reduce((sum, ret) => sum + Math.pow(ret - avgReturn, 2), 0) / returns.length;
  const stdDev = Math.sqrt(variance);
  
  if (stdDev === 0) return 0;
  return (avgReturn - riskFreeRate) / stdDev;
}

// ================================
// SINGLETON INSTANCE
// ================================

export const signalsApi = new SignalsApi();
export default signalsApi;
