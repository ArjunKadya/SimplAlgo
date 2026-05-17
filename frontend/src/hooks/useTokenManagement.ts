/**
 * Enhanced Token Management React Hook
 * Provides seamless token management integration for React components
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import { 
  EnhancedTokenManagementApi,
  TokenStatus,
  SystemStatus,
  TokenRefreshResponse,
  ConnectionTestResult,
  RecoveryInstructions,
  tokenManagementService,
  isTokenExpiredError,
  formatTokenStatus,
  getNextAction
} from '../services/api/tokenManagement';

// ================================
// TYPES
// ================================

export interface UseTokenManagementOptions {
  autoStart?: boolean;
  checkInterval?: number;
  enablePeriodicCheck?: boolean;
  onTokenExpired?: (status: TokenStatus) => void;
  onTokenRefreshed?: (response: TokenRefreshResponse) => void;
  onError?: (error: Error) => void;
  onStatusChange?: (status: TokenStatus) => void;
}

export interface TokenManagementState {
  // Current status
  status: TokenStatus | null;
  systemStatus: SystemStatus | null;
  
  // Loading states
  loading: boolean;
  validating: boolean;
  refreshing: boolean;
  testing: boolean;
  
  // Monitoring
  monitoring: boolean;
  periodicCheckActive: boolean;
  
  // Error handling
  error: string | null;
  lastError: Error | null;
  
  // Timestamps
  lastCheck: Date | null;
  lastRefresh: Date | null;
  
  // Recovery
  recoveryInstructions: RecoveryInstructions | null;
  connectionTest: ConnectionTestResult | null;
}

// ================================
// HOOK IMPLEMENTATION
// ================================

export function useTokenManagement(options: UseTokenManagementOptions = {}) {
  const {
    autoStart = true,
    checkInterval = 5,
    enablePeriodicCheck = true,
    onTokenExpired,
    onTokenRefreshed,
    onError,
    onStatusChange
  } = options;

  // State
  const [state, setState] = useState<TokenManagementState>({
    status: null,
    systemStatus: null,
    loading: false,
    validating: false,
    refreshing: false,
    testing: false,
    monitoring: false,
    periodicCheckActive: false,
    error: null,
    lastError: null,
    lastCheck: null,
    lastRefresh: null,
    recoveryInstructions: null,
    connectionTest: null
  });

  // Refs
  const apiRef = useRef(new EnhancedTokenManagementApi());
  const optionsRef = useRef(options);

  // Update options ref when options change
  useEffect(() => {
    optionsRef.current = options;
  }, [options]);

  // ================================
  // CORE FUNCTIONS
  // ================================

  const updateState = useCallback((updates: Partial<TokenManagementState>) => {
    setState(prev => ({ ...prev, ...updates }));
  }, []);

  const handleError = useCallback((error: Error, context: string = '') => {
    console.error(`Token Management Error ${context}:`, error);
    
    updateState({
      error: error.message,
      lastError: error,
      loading: false,
      validating: false,
      refreshing: false,
      testing: false
    });

    optionsRef.current.onError?.(error);
  }, [updateState]);

  const checkTokenStatus = useCallback(async (): Promise<TokenStatus | null> => {
    if (state.validating) return state.status;

    updateState({ validating: true, error: null });

    try {
      const response = await apiRef.current.getTokenStatus();
      const status = response.current_validation;

      updateState({
        status,
        systemStatus: response.system_status,
        validating: false,
        lastCheck: new Date(),
        error: null
      });

      // Trigger callbacks
      optionsRef.current.onStatusChange?.(status);

      if (status.status === 'expired') {
        optionsRef.current.onTokenExpired?.(status);
      }

      return status;
    } catch (error) {
      handleError(error as Error, 'checking status');
      return null;
    }
  }, [state.validating, state.status, updateState, handleError]);

  const validateToken = useCallback(async (): Promise<boolean> => {
    updateState({ validating: true, error: null });

    try {
      const result = await apiRef.current.validateToken();
      
      updateState({
        validating: false,
        lastCheck: new Date(),
        error: null
      });

      return result.is_valid;
    } catch (error) {
      handleError(error as Error, 'validating token');
      return false;
    }
  }, [updateState, handleError]);

  const refreshToken = useCallback(async (newToken: string): Promise<boolean> => {
    if (state.refreshing) return false;

    updateState({ refreshing: true, error: null });

    try {
      const response = await apiRef.current.refreshToken(newToken);
      
      updateState({
        refreshing: false,
        lastRefresh: new Date(),
        error: null
      });

      // Trigger callback
      optionsRef.current.onTokenRefreshed?.(response);

      // Recheck status after refresh
      await checkTokenStatus();

      return response.token_updated;
    } catch (error) {
      handleError(error as Error, 'refreshing token');
      return false;
    }
  }, [state.refreshing, updateState, handleError, checkTokenStatus]);

  const startMonitoring = useCallback(async (): Promise<boolean> => {
    try {
      await apiRef.current.startMonitoring();
      updateState({ monitoring: true });
      return true;
    } catch (error) {
      handleError(error as Error, 'starting monitoring');
      return false;
    }
  }, [updateState, handleError]);

  const stopMonitoring = useCallback(async (): Promise<boolean> => {
    try {
      await apiRef.current.stopMonitoring();
      updateState({ monitoring: false });
      return true;
    } catch (error) {
      handleError(error as Error, 'stopping monitoring');
      return false;
    }
  }, [updateState, handleError]);

  const testConnection = useCallback(async (): Promise<ConnectionTestResult | null> => {
    updateState({ testing: true, error: null });

    try {
      const result = await apiRef.current.testConnection();
      
      updateState({
        testing: false,
        connectionTest: result,
        error: null
      });

      return result;
    } catch (error) {
      handleError(error as Error, 'testing connection');
      return null;
    }
  }, [updateState, handleError]);

  const getRecoveryInstructions = useCallback(async (): Promise<RecoveryInstructions | null> => {
    try {
      const instructions = await apiRef.current.getRecoveryInstructions();
      updateState({ recoveryInstructions: instructions });
      return instructions;
    } catch (error) {
      handleError(error as Error, 'getting recovery instructions');
      return null;
    }
  }, [updateState, handleError]);

  const getLoginUrl = useCallback(async (): Promise<string | null> => {
    try {
      const response = await apiRef.current.getLoginUrl();
      return response.login_url;
    } catch (error) {
      handleError(error as Error, 'getting login URL');
      return null;
    }
  }, [handleError]);

  const handleCallback = useCallback(async (requestToken: string): Promise<boolean> => {
    try {
      const response = await apiRef.current.handleCallback(requestToken);
      
      // Store tokens
      localStorage.setItem('kite_access_token', response.access_token);
      localStorage.setItem('kite_user_id', response.user_id);
      
      // Refresh status
      await checkTokenStatus();
      
      return true;
    } catch (error) {
      handleError(error as Error, 'handling callback');
      return false;
    }
  }, [handleError, checkTokenStatus]);

  // ================================
  // PERIODIC CHECK MANAGEMENT
  // ================================

  const startPeriodicCheck = useCallback(() => {
    if (enablePeriodicCheck && !state.periodicCheckActive) {
      tokenManagementService.startPeriodicCheck(checkInterval);
      updateState({ periodicCheckActive: true });
    }
  }, [enablePeriodicCheck, state.periodicCheckActive, checkInterval, updateState]);

  const stopPeriodicCheck = useCallback(() => {
    if (state.periodicCheckActive) {
      tokenManagementService.stopPeriodicCheck();
      updateState({ periodicCheckActive: false });
    }
  }, [state.periodicCheckActive, updateState]);

  // ================================
  // EFFECTS
  // ================================

  // Initialize and setup event listeners
  useEffect(() => {
    const handleStatusUpdate = (data: any) => {
      updateState({
        status: data.current_validation,
        systemStatus: data.system_status,
        lastCheck: new Date()
      });
    };

    const handleTokenExpired = (status: TokenStatus) => {
      optionsRef.current.onTokenExpired?.(status);
    };

    const handleTokenRefreshed = (response: TokenRefreshResponse) => {
      updateState({ lastRefresh: new Date() });
      optionsRef.current.onTokenRefreshed?.(response);
    };

    const handleError = (error: Error) => {
      optionsRef.current.onError?.(error);
    };

    // Subscribe to events
    tokenManagementService.on('statusUpdate', handleStatusUpdate);
    tokenManagementService.on('tokenExpired', handleTokenExpired);
    tokenManagementService.on('tokenRefreshed', handleTokenRefreshed);
    tokenManagementService.on('error', handleError);

    // Initial check if autoStart is enabled
    if (autoStart) {
      checkTokenStatus();
    }

    // Start periodic check if enabled
    if (enablePeriodicCheck) {
      startPeriodicCheck();
    }

    // Cleanup
    return () => {
      tokenManagementService.off('statusUpdate', handleStatusUpdate);
      tokenManagementService.off('tokenExpired', handleTokenExpired);
      tokenManagementService.off('tokenRefreshed', handleTokenRefreshed);
      tokenManagementService.off('error', handleError);
      stopPeriodicCheck();
    };
  }, [autoStart, enablePeriodicCheck, checkTokenStatus, startPeriodicCheck, stopPeriodicCheck, updateState]);

  // ================================
  // UTILITY FUNCTIONS
  // ================================

  const getStatusDisplay = useCallback(() => {
    if (!state.status) return null;
    return formatTokenStatus(state.status);
  }, [state.status]);

  const getNextActionForStatus = useCallback(() => {
    if (!state.status) return null;
    return getNextAction(state.status);
  }, [state.status]);

  const isTokenValid = useCallback(() => {
    return state.status?.is_valid === true;
  }, [state.status]);

  const isTokenExpired = useCallback(() => {
    return state.status?.status === 'expired';
  }, [state.status]);

  const needsAttention = useCallback(() => {
    return state.status && !state.status.is_valid;
  }, [state.status]);

  // ================================
  // RETURN INTERFACE
  // ================================

  return {
    // State
    ...state,
    
    // Status helpers
    isTokenValid: isTokenValid(),
    isTokenExpired: isTokenExpired(),
    needsAttention: needsAttention(),
    statusDisplay: getStatusDisplay(),
    nextAction: getNextActionForStatus(),
    
    // Core functions
    checkStatus: checkTokenStatus,
    validateToken,
    refreshToken,
    testConnection,
    getRecoveryInstructions,
    getLoginUrl,
    handleCallback,
    
    // Monitoring functions
    startMonitoring,
    stopMonitoring,
    startPeriodicCheck,
    stopPeriodicCheck,
    
    // Utility functions
    formatStatus: formatTokenStatus,
    isExpiredError: isTokenExpiredError,
    
    // Reset functions
    clearError: () => updateState({ error: null, lastError: null }),
    reset: () => setState({
      status: null,
      systemStatus: null,
      loading: false,
      validating: false,
      refreshing: false,
      testing: false,
      monitoring: false,
      periodicCheckActive: false,
      error: null,
      lastError: null,
      lastCheck: null,
      lastRefresh: null,
      recoveryInstructions: null,
      connectionTest: null
    })
  };
}

// ================================
// ADDITIONAL HOOKS
// ================================

/**
 * Simplified hook for basic token status checking
 */
export function useTokenStatus() {
  const { status, loading, error, checkStatus, isTokenValid, isTokenExpired } = useTokenManagement({
    autoStart: true,
    enablePeriodicCheck: false
  });

  return {
    status,
    loading,
    error,
    isValid: isTokenValid,
    isExpired: isTokenExpired,
    refresh: checkStatus
  };
}

/**
 * Hook for token refresh flow
 */
export function useTokenRefresh() {
  const { 
    refreshing, 
    error, 
    refreshToken, 
    getLoginUrl, 
    handleCallback,
    getRecoveryInstructions 
  } = useTokenManagement({
    autoStart: false,
    enablePeriodicCheck: false
  });

  return {
    refreshing,
    error,
    refreshToken,
    getLoginUrl,
    handleCallback,
    getRecoveryInstructions
  };
}
