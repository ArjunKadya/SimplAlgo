/**
 * Enhanced Token Management Service
 * Frontend integration for automatic token expiry detection and handling
 */

import { apiClient, unwrapApiResponse } from './client';
import type { ApiResponse } from './types';

// ================================
// TYPES
// ================================

export interface TokenStatus {
  status: 'valid' | 'expired' | 'invalid' | 'unknown';
  message: string;
  timestamp: string;
  error_code?: string;
  is_valid: boolean;
}

export interface TokenValidationResult {
  validation_status: string;
  message: string;
  timestamp: string;
  error_code?: string;
  is_valid: boolean;
}

export interface TokenRefreshRequest {
  new_token: string;
}

export interface TokenRefreshResponse {
  token_updated: boolean;
  services_restarted: boolean;
  timestamp: string;
}

export interface MonitoringConfig {
  check_interval_minutes: number;
  max_retry_attempts: number;
  retry_delay_seconds: number;
  notification_channels: string[];
  auto_restart_services: boolean;
  fallback_to_offline_mode: boolean;
  monitoring_active: boolean;
}

export interface SystemStatus {
  monitoring_active: boolean;
  last_validation: {
    status: string;
    timestamp: string | null;
    message: string | null;
  };
  statistics: {
    total_validations: number;
    successful_validations: number;
    failed_validations: number;
    token_refreshes: number;
    last_refresh: string | null;
    uptime_start: string;
  };
  configuration: MonitoringConfig;
  validation_history_count: number;
  uptime: string;
  recent_validations: Array<{
    status: string;
    timestamp: string;
    message: string;
  }>;
}

export interface RecoveryInstructions {
  login_url: string;
  instructions: string[];
  api_endpoints: Record<string, string>;
  timestamp: string;
}

export interface ConnectionTestResult {
  overall_status: 'healthy' | 'degraded' | 'failed';
  successful_tests: number;
  total_tests: number;
  test_results: Record<string, {
    success: boolean;
    data?: any;
    error?: string;
  }>;
  timestamp: string;
  recommendation: string;
}

// ================================
// ENHANCED TOKEN MANAGEMENT API
// ================================

export class EnhancedTokenManagementApi {

  /**
   * Get comprehensive token status
   */
  async getTokenStatus(): Promise<{
    current_validation: TokenStatus;
    system_status: SystemStatus;
    recommendations: string[];
  }> {
    const response = await apiClient.get<any>('/api/v3/token/status');
    return unwrapApiResponse(response);
  }

  /**
   * Manually trigger token validation
   */
  async validateToken(): Promise<TokenValidationResult> {
    const response = await apiClient.post<TokenValidationResult>('/api/v3/token/validate');
    return unwrapApiResponse(response);
  }

  /**
   * Refresh access token
   */
  async refreshToken(newToken: string): Promise<TokenRefreshResponse> {
    const response = await apiClient.post<TokenRefreshResponse>('/api/v3/token/refresh', {
      new_token: newToken
    });
    return unwrapApiResponse(response);
  }

  /**
   * Start automatic token monitoring
   */
  async startMonitoring(): Promise<{ monitoring_active: boolean; check_interval_minutes: number }> {
    const response = await apiClient.post<any>('/api/v3/token/monitoring/start');
    return unwrapApiResponse(response);
  }

  /**
   * Stop automatic token monitoring
   */
  async stopMonitoring(): Promise<{ monitoring_active: boolean }> {
    const response = await apiClient.post<any>('/api/v3/token/monitoring/stop');
    return unwrapApiResponse(response);
  }

  /**
   * Get monitoring configuration
   */
  async getMonitoringConfig(): Promise<MonitoringConfig> {
    const response = await apiClient.get<MonitoringConfig>('/api/v3/token/monitoring/config');
    return unwrapApiResponse(response);
  }

  /**
   * Update monitoring configuration
   */
  async updateMonitoringConfig(config: Partial<MonitoringConfig>): Promise<MonitoringConfig> {
    const response = await apiClient.post<MonitoringConfig>('/api/v3/token/monitoring/config', config);
    return unwrapApiResponse(response);
  }

  /**
   * Get token validation history
   */
  async getValidationHistory(limit: number = 50): Promise<{
    validation_history: Array<{
      status: string;
      message: string;
      timestamp: string;
      error_code?: string;
    }>;
    total_validations: number;
    statistics: SystemStatus['statistics'];
  }> {
    const response = await apiClient.get<any>(`/api/v3/token/history?limit=${limit}`);
    return unwrapApiResponse(response);
  }

  /**
   * Get recovery instructions
   */
  async getRecoveryInstructions(): Promise<RecoveryInstructions> {
    const response = await apiClient.get<RecoveryInstructions>('/api/v3/token/recovery/instructions');
    return unwrapApiResponse(response);
  }

  /**
   * Test connection to Kite API
   */
  async testConnection(): Promise<ConnectionTestResult> {
    const response = await apiClient.post<ConnectionTestResult>('/api/v3/token/test-connection');
    return unwrapApiResponse(response);
  }

  // ================================
  // LEGACY API SUPPORT
  // ================================

  /**
   * Get login URL (legacy support)
   */
  async getLoginUrl(): Promise<{ login_url: string }> {
    const response = await apiClient.get<{ login_url: string }>('/api/v3/auth/login');
    return unwrapApiResponse(response);
  }

  /**
   * Handle OAuth callback (legacy support)
   */
  async handleCallback(requestToken: string): Promise<{
    access_token: string;
    user_id: string;
    user_name: string;
  }> {
    const response = await apiClient.get<any>(`/api/v3/auth/callback?request_token=${requestToken}`);
    return unwrapApiResponse(response);
  }
}

// ================================
// TOKEN MANAGEMENT HOOK
// ================================

export interface UseTokenManagementOptions {
  autoStart?: boolean;
  checkInterval?: number;
  onTokenExpired?: (status: TokenStatus) => void;
  onTokenRefreshed?: (response: TokenRefreshResponse) => void;
  onError?: (error: Error) => void;
}

export interface TokenManagementState {
  status: TokenStatus | null;
  systemStatus: SystemStatus | null;
  monitoring: boolean;
  loading: boolean;
  error: string | null;
  lastCheck: Date | null;
}

// Note: This would be implemented as a React hook in a separate file
export class TokenManagementService {
  private api: EnhancedTokenManagementApi;
  private checkInterval?: NodeJS.Timeout;
  private eventListeners: Map<string, Function[]> = new Map();

  constructor() {
    this.api = new EnhancedTokenManagementApi();
  }

  /**
   * Subscribe to token management events
   */
  on(event: string, callback: Function): void {
    if (!this.eventListeners.has(event)) {
      this.eventListeners.set(event, []);
    }
    this.eventListeners.get(event)!.push(callback);
  }

  /**
   * Unsubscribe from token management events
   */
  off(event: string, callback: Function): void {
    const listeners = this.eventListeners.get(event);
    if (listeners) {
      const index = listeners.indexOf(callback);
      if (index > -1) {
        listeners.splice(index, 1);
      }
    }
  }

  /**
   * Emit token management events
   */
  private emit(event: string, data: any): void {
    const listeners = this.eventListeners.get(event) || [];
    listeners.forEach(callback => callback(data));
  }

  /**
   * Start periodic token checking
   */
  async startPeriodicCheck(intervalMinutes: number = 5): Promise<void> {
    if (this.checkInterval) {
      clearInterval(this.checkInterval);
    }

    this.checkInterval = setInterval(async () => {
      try {
        const status = await this.api.getTokenStatus();
        this.emit('statusUpdate', status);

        if (status.current_validation.status === 'expired') {
          this.emit('tokenExpired', status.current_validation);
        }
      } catch (error) {
        this.emit('error', error);
      }
    }, intervalMinutes * 60 * 1000);
  }

  /**
   * Stop periodic token checking
   */
  stopPeriodicCheck(): void {
    if (this.checkInterval) {
      clearInterval(this.checkInterval);
      this.checkInterval = undefined;
    }
  }

  /**
   * Check token status immediately
   */
  async checkTokenStatus(): Promise<TokenStatus> {
    try {
      const response = await this.api.getTokenStatus();
      this.emit('statusUpdate', response);
      return response.current_validation;
    } catch (error) {
      this.emit('error', error);
      throw error;
    }
  }

  /**
   * Refresh token with new access token
   */
  async refreshToken(newToken: string): Promise<TokenRefreshResponse> {
    try {
      const response = await this.api.refreshToken(newToken);
      this.emit('tokenRefreshed', response);
      
      // Update localStorage
      localStorage.setItem('kite_access_token', newToken);
      
      return response;
    } catch (error) {
      this.emit('error', error);
      throw error;
    }
  }

  /**
   * Get recovery instructions for expired token
   */
  async getRecoveryInstructions(): Promise<RecoveryInstructions> {
    return this.api.getRecoveryInstructions();
  }

  /**
   * Start backend monitoring
   */
  async startBackendMonitoring(): Promise<void> {
    try {
      const response = await this.api.startMonitoring();
      this.emit('monitoringStarted', response);
    } catch (error) {
      this.emit('error', error);
      throw error;
    }
  }

  /**
   * Stop backend monitoring
   */
  async stopBackendMonitoring(): Promise<void> {
    try {
      const response = await this.api.stopMonitoring();
      this.emit('monitoringStopped', response);
    } catch (error) {
      this.emit('error', error);
      throw error;
    }
  }

  /**
   * Test API connection
   */
  async testConnection(): Promise<ConnectionTestResult> {
    return this.api.testConnection();
  }

  /**
   * Cleanup resources
   */
  destroy(): void {
    this.stopPeriodicCheck();
    this.eventListeners.clear();
  }
}

// ================================
// GLOBAL INSTANCE
// ================================

export const tokenManagementService = new TokenManagementService();

// ================================
// UTILITY FUNCTIONS
// ================================

/**
 * Check if token is expired based on API response
 */
export function isTokenExpiredError(error: any): boolean {
  if (error?.status === 401 || error?.status === 403) {
    return true;
  }
  
  const message = error?.message?.toLowerCase() || '';
  const responseText = error?.response?.message?.toLowerCase() || '';
  
  const expiredPatterns = [
    'token',
    'expired',
    'unauthorized',
    'authentication',
    'session',
    'invalid'
  ];
  
  return expiredPatterns.some(pattern => 
    message.includes(pattern) || responseText.includes(pattern)
  );
}

/**
 * Format token status for display
 */
export function formatTokenStatus(status: TokenStatus): {
  color: string;
  icon: string;
  text: string;
} {
  switch (status.status) {
    case 'valid':
      return {
        color: 'text-green-600',
        icon: '✅',
        text: 'Token Active'
      };
    case 'expired':
      return {
        color: 'text-red-600',
        icon: '🚨',
        text: 'Token Expired'
      };
    case 'invalid':
      return {
        color: 'text-orange-600',
        icon: '⚠️',
        text: 'Token Invalid'
      };
    default:
      return {
        color: 'text-gray-600',
        icon: '❓',
        text: 'Status Unknown'
      };
  }
}

/**
 * Get next action based on token status
 */
export function getNextAction(status: TokenStatus): {
  action: string;
  description: string;
  priority: 'low' | 'medium' | 'high';
} {
  switch (status.status) {
    case 'valid':
      return {
        action: 'monitor',
        description: 'Enable automatic monitoring',
        priority: 'low'
      };
    case 'expired':
      return {
        action: 'refresh',
        description: 'Refresh token immediately',
        priority: 'high'
      };
    case 'invalid':
      return {
        action: 'reconfigure',
        description: 'Check API credentials',
        priority: 'high'
      };
    default:
      return {
        action: 'diagnose',
        description: 'Run connection test',
        priority: 'medium'
      };
  }
}
