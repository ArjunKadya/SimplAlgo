import { useState, useEffect, useCallback } from 'react';

export interface TokenStatus {
  isValid: boolean;
  status: 'valid' | 'expired' | 'invalid' | 'unknown' | 'checking';
  message: string;
  lastChecked?: Date;
  userInfo?: {
    userName: string;
    userId: string;
    broker: string;
  };
}

export interface TokenManagerHook {
  tokenStatus: TokenStatus;
  isLoading: boolean;
  error: string | null;
  validateToken: () => Promise<void>;
  refreshToken: (newToken: string) => Promise<boolean>;
  startMonitoring: () => Promise<void>;
  stopMonitoring: () => Promise<void>;
  isMonitoring: boolean;
  getLoginUrl: () => Promise<{ loginUrl: string; apiKey: string; instructions: string[] } | null>;
  exchangeToken: (requestToken: string) => Promise<boolean>;
}

export const useTokenManager = (): TokenManagerHook => {
  const [tokenStatus, setTokenStatus] = useState<TokenStatus>({
    isValid: false,
    status: 'unknown',
    message: 'Token status not checked yet'
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isMonitoring, setIsMonitoring] = useState(false);

  const validateToken = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v3/token/validate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const data = await response.json();
      
      if (data.status === 'success') {
        setTokenStatus({
          isValid: data.data.is_valid,
          status: data.data.validation_status,
          message: data.data.message,
          lastChecked: new Date(),
        });
      } else {
        throw new Error(data.message || 'Token validation failed');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error occurred';
      setError(errorMessage);
      setTokenStatus({
        isValid: false,
        status: 'unknown',
        message: errorMessage,
        lastChecked: new Date(),
      });
    } finally {
      setIsLoading(false);
    }
  }, []);

  const refreshToken = useCallback(async (newToken: string): Promise<boolean> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v3/token/refresh', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ new_token: newToken }),
      });
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const data = await response.json();
      
      if (data.status === 'success') {
        setTokenStatus({
          isValid: true,
          status: 'valid',
          message: 'Token refreshed successfully',
          lastChecked: new Date(),
        });
        return true;
      } else {
        throw new Error(data.message || 'Token refresh failed');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Token refresh failed';
      setError(errorMessage);
      return false;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const startMonitoring = useCallback(async () => {
    try {
      const response = await fetch('/api/v3/token/monitoring/start', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        setIsMonitoring(true);
      } else {
        throw new Error('Failed to start monitoring');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start monitoring');
    }
  }, []);

  const stopMonitoring = useCallback(async () => {
    try {
      const response = await fetch('/api/v3/token/monitoring/stop', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        setIsMonitoring(false);
      } else {
        throw new Error('Failed to stop monitoring');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to stop monitoring');
    }
  }, []);

  // Check token status on mount
  useEffect(() => {
    validateToken();
  }, [validateToken]);

  // Check monitoring status on mount
  useEffect(() => {
    const checkMonitoringStatus = async () => {
      try {
        const response = await fetch('/api/v3/token/monitoring/config');
        if (response.ok) {
          const data = await response.json();
          setIsMonitoring(data.data?.monitoring_active || false);
        }
      } catch {
        // Ignore errors for monitoring status check
      }
    };
    
    checkMonitoringStatus();
  }, []);

  const getLoginUrl = useCallback(async () => {
    try {
      const response = await fetch('/api/v3/token/login-url');
      if (response.ok) {
        const data = await response.json();
        return {
          loginUrl: data.data.login_url,
          apiKey: data.data.api_key,
          instructions: data.data.instructions
        };
      }
      return null;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to get login URL');
      return null;
    }
  }, []);

  const exchangeToken = useCallback(async (requestToken: string): Promise<boolean> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v3/token/exchange-token', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ request_token: requestToken }),
      });
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const data = await response.json();
      
      if (data.status === 'success') {
        setTokenStatus({
          isValid: true,
          status: 'valid',
          message: 'Token exchanged and validated successfully',
          lastChecked: new Date(),
          userInfo: data.data.user_info,
        });
        return true;
      } else {
        throw new Error(data.message || 'Token exchange failed');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Token exchange failed';
      setError(errorMessage);
      return false;
    } finally {
      setIsLoading(false);
    }
  }, []);

  return {
    tokenStatus,
    isLoading,
    error,
    validateToken,
    refreshToken,
    startMonitoring,
    stopMonitoring,
    isMonitoring,
    getLoginUrl,
    exchangeToken,
  };
};
