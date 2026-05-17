import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Activity, 
  Wifi, 
  WifiOff, 
  AlertCircle, 
  CheckCircle, 
  Clock,
  Database,
  MessageSquare,
  TrendingUp,
  Settings
} from 'lucide-react';
import { webSocketService } from '@/services/api';

interface SystemMetrics {
  timestamp: string;
  websocket: {
    total_connections: number;
    active_subscriptions: number;
    queue_sizes: Record<string, number>;
    circuit_breaker_status: any;
  };
  error_recovery: {
    total_errors: number;
    recovered_errors: number;
    failed_recoveries: number;
  };
  database: {
    database_size_mb: number;
    historical_data_count: number;
    trading_signals_count: number;
  };
}

interface ConnectionStatus {
  connected: boolean;
  reconnectAttempts: number;
  lastActivity: Date;
  bufferSize: number;
}

const EnhancedSystemMonitor: React.FC = () => {
  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>({
    connected: false,
    reconnectAttempts: 0,
    lastActivity: new Date(),
    bufferSize: 0,
  });
  
  const [systemMetrics, setSystemMetrics] = useState<SystemMetrics | null>(null);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [isConnecting, setIsConnecting] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());

  // Initialize WebSocket connection and subscriptions
  useEffect(() => {
    const initializeConnection = async () => {
      try {
        setIsConnecting(true);
        await webSocketService.connect();
        
        // Subscribe to system monitoring channels
        await webSocketService.subscribe('system_status', handleSystemUpdate);
        await webSocketService.subscribe('error_alerts', handleErrorAlert);
        await webSocketService.subscribe('connection_failed', handleConnectionFailed);
        
        // Update connection status
        updateConnectionStatus();
        
        console.log('Enhanced WebSocket monitoring initialized');
      } catch (error) {
        console.error('Failed to initialize WebSocket monitoring:', error);
      } finally {
        setIsConnecting(false);
      }
    };

    initializeConnection();

    // Set up periodic status updates
    const statusInterval = setInterval(updateConnectionStatus, 5000);
    const metricsInterval = setInterval(fetchSystemMetrics, 30000);

    return () => {
      clearInterval(statusInterval);
      clearInterval(metricsInterval);
      webSocketService.disconnect();
    };
  }, []);

  const updateConnectionStatus = useCallback(() => {
    const status = webSocketService.getConnectionStatus();
    setConnectionStatus(status);
    setLastUpdate(new Date());
  }, []);

  const fetchSystemMetrics = useCallback(async () => {
    try {
      const response = await fetch('/api/v3/system/metrics');
      const result = await response.json();
      
      if (result.status === 'success') {
        setSystemMetrics(result.data);
      }
    } catch (error) {
      console.error('Failed to fetch system metrics:', error);
    }
  }, []);

  const handleSystemUpdate = useCallback((data: any) => {
    console.log('System update received:', data);
    setLastUpdate(new Date());
  }, []);

  const handleErrorAlert = useCallback((alert: any) => {
    console.log('Error alert received:', alert);
    setAlerts(prev => [alert, ...prev.slice(0, 9)]); // Keep last 10 alerts
  }, []);

  const handleConnectionFailed = useCallback((data: any) => {
    console.error('Connection failed:', data);
    setAlerts(prev => [{
      type: 'connection_error',
      severity: 'HIGH',
      message: `Connection failed after ${data.attempts} attempts`,
      timestamp: new Date().toISOString()
    }, ...prev.slice(0, 9)]);
  }, []);

  const handleReconnect = async () => {
    try {
      setIsConnecting(true);
      webSocketService.disconnect();
      await new Promise(resolve => setTimeout(resolve, 1000)); // Brief delay
      await webSocketService.connect();
      updateConnectionStatus();
    } catch (error) {
      console.error('Manual reconnection failed:', error);
    } finally {
      setIsConnecting(false);
    }
  };

  const getConnectionStatusColor = () => {
    if (isConnecting) return 'yellow';
    return connectionStatus.connected ? 'green' : 'red';
  };

  const getConnectionStatusIcon = () => {
    if (isConnecting) return <Clock className="h-4 w-4" />;
    return connectionStatus.connected ? <Wifi className="h-4 w-4" /> : <WifiOff className="h-4 w-4" />;
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Enhanced System Monitor</h1>
        <div className="flex items-center space-x-4">
          <Badge 
            variant={connectionStatus.connected ? "default" : "destructive"}
            className="flex items-center space-x-2"
          >
            {getConnectionStatusIcon()}
            <span>
              {isConnecting ? 'Connecting...' : 
               connectionStatus.connected ? 'Connected' : 'Disconnected'}
            </span>
          </Badge>
          <Button 
            onClick={handleReconnect} 
            disabled={isConnecting || connectionStatus.connected}
            size="sm"
          >
            Reconnect
          </Button>
        </div>
      </div>

      {/* Connection Status Card */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Activity className="h-5 w-5" />
            <span>Connection Status</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">
                {connectionStatus.connected ? 'ONLINE' : 'OFFLINE'}
              </div>
              <div className="text-sm text-gray-500">Status</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-orange-600">
                {connectionStatus.reconnectAttempts}
              </div>
              <div className="text-sm text-gray-500">Reconnect Attempts</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">
                {connectionStatus.bufferSize}
              </div>
              <div className="text-sm text-gray-500">Buffer Size</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {Math.round((Date.now() - connectionStatus.lastActivity.getTime()) / 1000)}s
              </div>
              <div className="text-sm text-gray-500">Last Activity</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* System Metrics Grid */}
      {systemMetrics && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* WebSocket Metrics */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <MessageSquare className="h-5 w-5" />
                <span>WebSocket</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Connections:</span>
                  <span className="font-semibold">{systemMetrics.websocket.total_connections}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Subscriptions:</span>
                  <span className="font-semibold">{systemMetrics.websocket.active_subscriptions}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Queue Status:</span>
                  <Badge variant="outline">
                    {Object.values(systemMetrics.websocket.queue_sizes).reduce((a, b) => a + b, 0)} msgs
                  </Badge>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Error Recovery Metrics */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Settings className="h-5 w-5" />
                <span>Error Recovery</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Total Errors:</span>
                  <span className="font-semibold text-red-600">
                    {systemMetrics.error_recovery.total_errors}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Recovered:</span>
                  <span className="font-semibold text-green-600">
                    {systemMetrics.error_recovery.recovered_errors}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Success Rate:</span>
                  <Badge variant="outline">
                    {systemMetrics.error_recovery.total_errors > 0 ? 
                     Math.round((systemMetrics.error_recovery.recovered_errors / 
                                systemMetrics.error_recovery.total_errors) * 100) : 100}%
                  </Badge>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Database Metrics */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Database className="h-5 w-5" />
                <span>Database</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Size:</span>
                  <span className="font-semibold">{systemMetrics.database.database_size_mb} MB</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Historical Data:</span>
                  <span className="font-semibold">{systemMetrics.database.historical_data_count.toLocaleString()}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Signals:</span>
                  <span className="font-semibold">{systemMetrics.database.trading_signals_count}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Recent Alerts */}
      {alerts.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <AlertCircle className="h-5 w-5" />
              <span>Recent Alerts</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {alerts.map((alert, index) => (
                <Alert key={index} variant={alert.severity === 'HIGH' ? 'destructive' : 'default'}>
                  <AlertDescription className="flex justify-between items-center">
                    <span>{alert.message}</span>
                    <span className="text-xs text-gray-500">
                      {new Date(alert.timestamp).toLocaleTimeString()}
                    </span>
                  </AlertDescription>
                </Alert>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Status Footer */}
      <div className="text-center text-sm text-gray-500">
        <p>Last updated: {lastUpdate.toLocaleTimeString()}</p>
        <p>Enhanced Real-time Trading Platform v3.0</p>
      </div>
    </div>
  );
};

export default EnhancedSystemMonitor;
