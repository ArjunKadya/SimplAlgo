/**
 * Master Signal API Service
 * Bridges frontend with backend master signal generation and storage
 */

import { apiClient, unwrapApiResponse } from './client';

// ================================
// TYPE DEFINITIONS
// ================================

export interface MasterSignalRequest {
  market_data: Record<string, any>;
  account_balance?: number;
  symbols?: string[];
}

export interface MasterSignalResponse {
  status: 'SUCCESS' | 'NO_SIGNAL' | 'ERROR';
  signal?: {
    action: 'BUY' | 'SELL' | 'WAIT';
    confidence: number;
    strength: 'WEAK' | 'MODERATE' | 'STRONG';
    symbol: string;
    position_size: number;
    target_price?: number;
    stop_loss?: number;
    reasoning: string;
    timeframe: string;
    risk_reward_ratio?: number;
    strategy_agreement: number;
    traffic_light: 'GREEN' | 'YELLOW' | 'RED';
  };
  raw_signal?: {
    action: string;
    confidence: number;
    strength: string;
    symbol: string;
    position_size: number;
    target_price?: number;
    stop_loss?: number;
    reasoning: string;
    timeframe: string;
    market_context: Record<string, any>;
    risk_reward_ratio?: number;
    strategy_agreement: number;
    expires_at: string;
  };
  message?: string;
  timestamp: string;
}

export interface QuickSignalResponse {
  signals: Array<{
    action: 'BUY' | 'SELL' | 'WAIT';
    symbol: string;
    confidence: number;
    position_size: number;
    reasoning: string;
    strategies_agreed: number;
    total_strategies: number;
    traffic_light: 'GREEN' | 'YELLOW' | 'RED';
  }>;
  timestamp: string;
}

export interface SignalHistoryResponse {
  signals: Array<{
    id: string;
    symbol: string;
    action: string;
    confidence: number;
    timestamp: string;
    status: 'ACTIVE' | 'EXPIRED' | 'EXECUTED';
    performance?: {
      pnl: number;
      pnl_percent: number;
      holding_period: number;
    };
  }>;
  total: number;
  page: number;
  per_page: number;
}

// ================================
// MASTER SIGNAL API CLASS
// ================================

export class MasterSignalApi {
  /**
   * Generate a new master signal
   */
  async generateMasterSignal(request: MasterSignalRequest): Promise<MasterSignalResponse> {
    const response = await apiClient.post<MasterSignalResponse>(
      '/master-signal/generate',
      request
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get current active master signal for a symbol
   */
  async getCurrentSignal(symbol: string = 'NIFTY'): Promise<MasterSignalResponse> {
    const response = await apiClient.get<MasterSignalResponse>(
      `/master-signal/current?symbol=${symbol}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get quick signals for multiple symbols (compact format)
   */
  async getQuickSignals(symbols: string[] = ['NIFTY', 'BANKNIFTY']): Promise<QuickSignalResponse> {
    const response = await apiClient.post<QuickSignalResponse>(
      '/master-signal/quick',
      { symbols }
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get signal history with pagination
   */
  async getSignalHistory(
    symbol?: string,
    page: number = 1,
    perPage: number = 20,
    status?: 'ACTIVE' | 'EXPIRED' | 'EXECUTED'
  ): Promise<SignalHistoryResponse> {
    const params = new URLSearchParams({
      page: page.toString(),
      per_page: perPage.toString(),
    });
    
    if (symbol) params.append('symbol', symbol);
    if (status) params.append('status', status);

    const response = await apiClient.get<SignalHistoryResponse>(
      `/master-signal/history?${params.toString()}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Get signal performance analytics
   */
  async getSignalAnalytics(signalId: string): Promise<any> {
    const response = await apiClient.get(
      `/master-signal/analytics/${signalId}`
    );
    return unwrapApiResponse(response);
  }

  /**
   * Execute/track a signal
   */
  async executeSignal(signalId: string, quantity?: number): Promise<any> {
    const response = await apiClient.post(
      `/master-signal/execute/${signalId}`,
      { quantity }
    );
    return unwrapApiResponse(response);
  }
}

// ================================
// UTILITY FUNCTIONS
// ================================

export function getSignalColor(action: string, confidence: number): string {
  if (action === 'WAIT') return 'text-yellow-500';
  if (confidence < 0.3) return 'text-gray-500';
  if (confidence < 0.7) return action === 'BUY' ? 'text-green-400' : 'text-red-400';
  return action === 'BUY' ? 'text-green-500' : 'text-red-500';
}

export function getTrafficLightColor(trafficLight: string): string {
  switch (trafficLight) {
    case 'GREEN': return 'bg-green-500';
    case 'YELLOW': return 'bg-yellow-500';
    case 'RED': return 'bg-red-500';
    default: return 'bg-gray-500';
  }
}

export function formatSignalStrength(strength: string): string {
  return strength.charAt(0).toUpperCase() + strength.slice(1).toLowerCase();
}

export function calculateSignalScore(confidence: number, strategyAgreement: number): number {
  return Math.round((confidence * 0.7 + strategyAgreement * 0.3) * 100);
}

// ================================
// SINGLETON INSTANCE
// ================================

export const masterSignalApi = new MasterSignalApi();
export default masterSignalApi;
