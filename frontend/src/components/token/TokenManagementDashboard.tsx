/**
 * Token Management Dashboard Component
 * Comprehensive UI for managing Zerodha token lifecycle
 */

import React, { useState, useEffect } from 'react';
import { useTokenManagement } from '../../hooks/useTokenManagement';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Alert, AlertDescription } from '../ui/alert';
import { 
  RefreshCw, 
  AlertTriangle, 
  CheckCircle, 
  XCircle, 
  Clock, 
  Settings,
  ExternalLink,
  Copy,
  Play,
  Pause,
  TestTube,
  BarChart3,
  Shield,
  Zap
} from 'lucide-react';

// ================================
// TYPES
// ================================

interface TokenManagementDashboardProps {
  className?: string;
  showAdvanced?: boolean;
  onTokenRefreshed?: () => void;
  onError?: (error: string) => void;
}

// ================================
// MAIN COMPONENT
// ================================

export const TokenManagementDashboard: React.FC<TokenManagementDashboardProps> = ({
  className = '',
  showAdvanced = true,
  onTokenRefreshed,
  onError
}) => {
  // State
  const [showRecovery, setShowRecovery] = useState(false);
  const [newToken, setNewToken] = useState('');
  const [showAdvancedPanel, setShowAdvancedPanel] = useState(false);
  const [copied, setCopied] = useState(false);

  // Token management hook
  const {
    status,
    systemStatus,
    loading,
    validating,
    refreshing,
    testing,
    monitoring,
    periodicCheckActive,
    error,
    lastCheck,
    lastRefresh,
    connectionTest,
    recoveryInstructions,
    isTokenValid,
    isTokenExpired,
    needsAttention,
    statusDisplay,
    nextAction,
    checkStatus,
    refreshToken,
    testConnection,
    getRecoveryInstructions,
    getLoginUrl,
    startMonitoring,
    stopMonitoring,
    startPeriodicCheck,
    stopPeriodicCheck,
    clearError
  } = useTokenManagement({
    autoStart: true,
    enablePeriodicCheck: true,
    checkInterval: 5,
    onTokenExpired: (status) => {
      setShowRecovery(true);
      getRecoveryInstructions();
    },
    onTokenRefreshed: () => {
      setShowRecovery(false);
      setNewToken('');
      onTokenRefreshed?.();
    },
    onError: (err) => {
      onError?.(err.message);
    }
  });

  // ================================
  // HANDLERS
  // ================================

  const handleRefreshToken = async () => {
    if (!newToken.trim()) {
      onError?.('Please enter a valid access token');
      return;
    }

    const success = await refreshToken(newToken.trim());
    if (success) {
      setNewToken('');
      setShowRecovery(false);
    }
  };

  const handleGetLoginUrl = async () => {
    const url = await getLoginUrl();
    if (url) {
      window.open(url, '_blank');
    }
  };

  const handleCopyUrl = async (url: string) => {
    try {
      await navigator.clipboard.writeText(url);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      // Fallback for older browsers
      const textArea = document.createElement('textarea');
      textArea.value = url;
      document.body.appendChild(textArea);
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  // ================================
  // RENDER HELPERS
  // ================================

  const renderStatusBadge = () => {
    if (!statusDisplay) return null;

    const variants: Record<string, 'default' | 'secondary' | 'destructive' | 'outline'> = {
      'text-green-600': 'default',
      'text-red-600': 'destructive',
      'text-orange-600': 'secondary',
      'text-gray-600': 'outline'
    };

    return (
      <Badge variant={variants[statusDisplay.color] || 'outline'} className="flex items-center gap-1">
        <span>{statusDisplay.icon}</span>
        <span>{statusDisplay.text}</span>
      </Badge>
    );
  };

  const renderNextAction = () => {
    if (!nextAction) return null;

    const priorityColors = {
      high: 'text-red-600',
      medium: 'text-yellow-600',
      low: 'text-blue-600'
    };

    return (
      <div className="flex items-center gap-2">
        <span className={`text-sm font-medium ${priorityColors[nextAction.priority]}`}>
          Next Action:
        </span>
        <span className="text-sm">{nextAction.description}</span>
      </div>
    );
  };

  // ================================
  // MAIN RENDER
  // ================================

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Error Alert */}
      {error && (
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription className="flex items-center justify-between">
            <span>{error}</span>
            <Button variant="outline" size="sm" onClick={clearError}>
              Dismiss
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {/* Main Status Card */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-xl font-semibold">Token Status</CardTitle>
          <div className="flex items-center gap-2">
            {renderStatusBadge()}
            <Button
              variant="outline"
              size="sm"
              onClick={checkStatus}
              disabled={validating}
              className="flex items-center gap-1"
            >
              <RefreshCw className={`h-3 w-3 ${validating ? 'animate-spin' : ''}`} />
              Check
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {/* Status Message */}
            {status && (
              <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
                <p className="text-sm">{status.message}</p>
                {status.timestamp && (
                  <p className="text-xs text-gray-500 mt-1">
                    Last checked: {new Date(status.timestamp).toLocaleString()}
                  </p>
                )}
              </div>
            )}

            {/* Next Action */}
            {renderNextAction()}

            {/* Quick Actions */}
            <div className="flex flex-wrap gap-2">
              {isTokenExpired && (
                <Button
                  variant="default"
                  onClick={() => setShowRecovery(true)}
                  className="flex items-center gap-1"
                >
                  <Zap className="h-3 w-3" />
                  Fix Token
                </Button>
              )}
              
              <Button
                variant="outline"
                onClick={testConnection}
                disabled={testing}
                className="flex items-center gap-1"
              >
                <TestTube className={`h-3 w-3 ${testing ? 'animate-pulse' : ''}`} />
                Test Connection
              </Button>

              {monitoring ? (
                <Button
                  variant="outline"
                  onClick={stopMonitoring}
                  className="flex items-center gap-1"
                >
                  <Pause className="h-3 w-3" />
                  Stop Monitoring
                </Button>
              ) : (
                <Button
                  variant="outline"
                  onClick={startMonitoring}
                  className="flex items-center gap-1"
                >
                  <Play className="h-3 w-3" />
                  Start Monitoring
                </Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Token Recovery Panel */}
      {(showRecovery || isTokenExpired) && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5" />
              Token Recovery
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {/* Recovery Instructions */}
              {recoveryInstructions && (
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <h4 className="font-medium">Fresh Login URL</h4>
                    <div className="flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleCopyUrl(recoveryInstructions.login_url)}
                        className="flex items-center gap-1"
                      >
                        <Copy className="h-3 w-3" />
                        {copied ? 'Copied!' : 'Copy'}
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={handleGetLoginUrl}
                        className="flex items-center gap-1"
                      >
                        <ExternalLink className="h-3 w-3" />
                        Open
                      </Button>
                    </div>
                  </div>
                  
                  <div className="p-2 bg-gray-100 dark:bg-gray-800 rounded text-xs font-mono break-all">
                    {recoveryInstructions.login_url}
                  </div>
                </div>
              )}

              {/* Token Input */}
              <div className="space-y-2">
                <label className="text-sm font-medium">New Access Token</label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={newToken}
                    onChange={(e) => setNewToken(e.target.value)}
                    placeholder="Enter your new access token here..."
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <Button
                    onClick={handleRefreshToken}
                    disabled={refreshing || !newToken.trim()}
                    className="flex items-center gap-1"
                  >
                    <RefreshCw className={`h-3 w-3 ${refreshing ? 'animate-spin' : ''}`} />
                    Update
                  </Button>
                </div>
              </div>

              {/* Step-by-step guide */}
              {recoveryInstructions && (
                <div className="space-y-2">
                  <h4 className="font-medium text-sm">Recovery Steps:</h4>
                  <ol className="text-sm text-gray-600 space-y-1">
                    {recoveryInstructions.instructions.slice(0, 5).map((instruction, index) => (
                      <li key={index} className="flex items-start gap-2">
                        <span className="flex-shrink-0 w-5 h-5 bg-blue-100 text-blue-600 rounded-full text-xs flex items-center justify-center font-medium">
                          {index + 1}
                        </span>
                        <span>{instruction}</span>
                      </li>
                    ))}
                  </ol>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Connection Test Results */}
      {connectionTest && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TestTube className="h-5 w-5" />
              Connection Test Results
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-medium">Overall Status:</span>
                <Badge variant={
                  connectionTest.overall_status === 'healthy' ? 'default' :
                  connectionTest.overall_status === 'degraded' ? 'secondary' : 'destructive'
                }>
                  {connectionTest.overall_status.toUpperCase()}
                </Badge>
              </div>
              
              <div className="text-sm text-gray-600">
                {connectionTest.successful_tests}/{connectionTest.total_tests} tests passed
              </div>

              <div className="text-sm">
                <span className="font-medium">Recommendation:</span> {connectionTest.recommendation}
              </div>

              {/* Test Details */}
              <div className="space-y-2">
                <h4 className="font-medium text-sm">Test Details:</h4>
                {Object.entries(connectionTest.test_results).map(([test, result]) => (
                  <div key={test} className="flex items-center justify-between text-sm">
                    <span className="capitalize">{test}:</span>
                    <div className="flex items-center gap-1">
                      {result.success ? (
                        <CheckCircle className="h-3 w-3 text-green-600" />
                      ) : (
                        <XCircle className="h-3 w-3 text-red-600" />
                      )}
                      <span className={result.success ? 'text-green-600' : 'text-red-600'}>
                        {result.success ? 'Pass' : 'Fail'}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Advanced Panel */}
      {showAdvanced && (
        <Card>
          <CardHeader>
            <CardTitle 
              className="flex items-center justify-between cursor-pointer"
              onClick={() => setShowAdvancedPanel(!showAdvancedPanel)}
            >
              <div className="flex items-center gap-2">
                <Settings className="h-5 w-5" />
                Advanced Settings
              </div>
              <Button variant="ghost" size="sm">
                {showAdvancedPanel ? '−' : '+'}
              </Button>
            </CardTitle>
          </CardHeader>
          {showAdvancedPanel && (
            <CardContent>
              <div className="space-y-4">
                {/* Monitoring Controls */}
                <div className="space-y-2">
                  <h4 className="font-medium">Monitoring</h4>
                  <div className="flex items-center gap-4">
                    <div className="flex items-center gap-2">
                      <span className="text-sm">Backend Monitoring:</span>
                      <Badge variant={monitoring ? 'default' : 'secondary'}>
                        {monitoring ? 'Active' : 'Inactive'}
                      </Badge>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm">Periodic Check:</span>
                      <Badge variant={periodicCheckActive ? 'default' : 'secondary'}>
                        {periodicCheckActive ? 'Active' : 'Inactive'}
                      </Badge>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    {periodicCheckActive ? (
                      <Button variant="outline" size="sm" onClick={stopPeriodicCheck}>
                        Stop Periodic Check
                      </Button>
                    ) : (
                      <Button variant="outline" size="sm" onClick={startPeriodicCheck}>
                        Start Periodic Check
                      </Button>
                    )}
                  </div>
                </div>

                {/* System Status */}
                {systemStatus && (
                  <div className="space-y-2">
                    <h4 className="font-medium">System Statistics</h4>
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <span className="text-gray-600">Total Validations:</span>
                        <div className="font-medium">{systemStatus.statistics.total_validations}</div>
                      </div>
                      <div>
                        <span className="text-gray-600">Success Rate:</span>
                        <div className="font-medium">
                          {systemStatus.statistics.total_validations > 0 
                            ? Math.round((systemStatus.statistics.successful_validations / systemStatus.statistics.total_validations) * 100)
                            : 0}%
                        </div>
                      </div>
                      <div>
                        <span className="text-gray-600">Token Refreshes:</span>
                        <div className="font-medium">{systemStatus.statistics.token_refreshes}</div>
                      </div>
                      <div>
                        <span className="text-gray-600">Uptime:</span>
                        <div className="font-medium">{systemStatus.uptime}</div>
                      </div>
                    </div>
                  </div>
                )}

                {/* Recent Activity */}
                {systemStatus?.recent_validations && systemStatus.recent_validations.length > 0 && (
                  <div className="space-y-2">
                    <h4 className="font-medium">Recent Activity</h4>
                    <div className="space-y-1 max-h-32 overflow-y-auto">
                      {systemStatus.recent_validations.map((validation, index) => (
                        <div key={index} className="flex items-center justify-between text-xs p-2 bg-gray-50 dark:bg-gray-800 rounded">
                          <span>{validation.message.substring(0, 40)}...</span>
                          <div className="flex items-center gap-1">
                            <Badge variant={validation.status === 'valid' ? 'default' : 'secondary'} className="text-xs">
                              {validation.status}
                            </Badge>
                            <span className="text-gray-500">
                              {new Date(validation.timestamp).toLocaleTimeString()}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </CardContent>
          )}
        </Card>
      )}
    </div>
  );
};
