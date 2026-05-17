/**
 * Unified API Client - Single Source of Truth
 * Consolidates all API functionality for SimplAlgo platform
 */

import { 
  ApiClient, 
  apiClient, 
  quantClient, 
  kiteApiClient, 
  backendApiClient,
  unwrapApiResponse,
  ApiError
} from './client';

// ================================
// CONFIGURATION
// ================================

export const API_CONFIG = {
  BASE_URL: '/api/v3',
  QUANT_BASE_URL: '/api/v3', // Unified under same base
  TIMEOUT: 30000,
  RETRY_ATTEMPTS: 3,
  RETRY_DELAY: 1000,
} as const;

// ================================
// RESPONSE HELPERS
// ================================

export function isApiError(error: any): error is ApiError {
  return error instanceof ApiError;
}

// ================================
// RE-EXPORT CLIENT INSTANCES
// ================================

export { 
  apiClient, 
  quantClient, 
  kiteApiClient, 
  backendApiClient,
  unwrapApiResponse,
  ApiClient,
  ApiError
};

// ================================
// UNIFIED API MODULES
// ================================

// Re-export all API modules
export { marketDataApi, calculateChange, formatPrice, getPriceChangeColor } from './market';
export { tradingApi, calculatePnL, validateOrder, getOrderStatusColor } from './trading';
export { authApi, isTokenExpired, getTokenExpiryTime, formatAuthError } from './auth';
export { quantApi, calculateSignalStrength, getRegimeColor, formatVolatility } from './quant';
export { webSocketService, createTestWebSocket, isWebSocketSupported } from './enhanced_websocket';
export { masterSignalApi, getSignalColor, getTrafficLightColor, formatSignalStrength, calculateSignalScore } from './masterSignal';
export { signalsApi, calculateSignalROI, getSignalStatusColor, formatHoldingPeriod, getPerformanceGrade } from './signals';
export { analyticsApi, formatPercentage, formatCurrency, getRiskColor, getPerformanceColor } from './analytics';

// Export all types
export * from './types';

// ================================
// UNIFIED API INTERFACE
// ================================

/**
 * Main API interface that provides access to all services
 */
export const api = {
  // Core services
  market: () => import('./market').then(m => m.marketDataApi),
  trading: () => import('./trading').then(m => m.tradingApi),
  auth: () => import('./auth').then(m => m.authApi),
  quant: () => import('./quant').then(m => m.quantApi),
  websocket: () => import('./enhanced_websocket').then(m => m.webSocketService),
  masterSignal: () => import('./masterSignal').then(m => m.masterSignalApi),
  signals: () => import('./signals').then(m => m.signalsApi),
  analytics: () => import('./analytics').then(m => m.analyticsApi),

  // Client instances
  clients: {
    default: apiClient,
    kite: kiteApiClient,
    backend: backendApiClient,
    quant: quantClient,
  },
};

// ================================
// LEGACY EXPORTS (for backward compatibility)
// ================================

export default apiClient;
export type { ApiResponse, ErrorResponse } from './types';
