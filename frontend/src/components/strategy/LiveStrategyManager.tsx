/**
 * Live Strategy Manager - Real-time Strategy Execution Engine
 * Live monitoring, execution tracking, performance analytics
 */

import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Label } from '../ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../ui/tabs';
import { Progress } from '../ui/progress';
import { Alert, AlertDescription } from '../ui/alert';
import { tradingApi } from '../../services/api/trading';
import { Position, Order, StrategyPerformance } from '../../services/api/types';
import { 
  Play,
  Pause,
  Square,
  Settings,
  BarChart3,
  Target,
  Zap,
  RefreshCw,
  AlertTriangle,
  CheckCircle,
  Activity
} from 'lucide-react';

interface LiveStrategy {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'paused' | 'stopped' | 'error';
  type: 'momentum' | 'mean_reversion' | 'volatility' | 'arbitrage' | 'ml_ensemble';
  allocation: number;
  current_pnl: number;
  current_pnl_percent: number;
  positions_count: number;
  last_signal: string;
  created_at: string;
  parameters: Record<string, any>;
  risk_limits: {
    max_position_size: number;
    max_daily_loss: number;
    max_drawdown: number;
    position_limit: number;
  };
}

interface StrategySignal {
  id: string;
  strategy_id: string;
  timestamp: string;
  action: 'BUY' | 'SELL' | 'HOLD';
  instrument: string;
  quantity: number;
  price: number;
  confidence: number;
  reasoning: string;
  status: 'pending' | 'executed' | 'rejected' | 'cancelled';
}

interface ExecutionMetrics {
  total_signals: number;
  executed_signals: number;
  execution_rate: number;
  avg_slippage: number;
  avg_execution_time: number;
  rejected_count: number;
}

export const LiveStrategyManager: React.FC = () => {
  const [strategies, setStrategies] = useState<LiveStrategy[]>([
    {
      id: 'strategy_1',
      name: 'NIFTY ML Momentum',
      description: 'Machine learning based momentum strategy for NIFTY index',
      status: 'active',
      type: 'ml_ensemble',
      allocation: 500000,
      current_pnl: 18750,
      current_pnl_percent: 3.75,
      positions_count: 3,
      last_signal: '2025-08-20T10:30:00Z',
      created_at: '2025-08-01T09:00:00Z',
      parameters: {
        lookback_period: 20,
        signal_threshold: 0.75,
        position_size: 0.15,
        stop_loss: 3.0,
        take_profit: 6.0
      },
      risk_limits: {
        max_position_size: 100000,
        max_daily_loss: 15000,
        max_drawdown: 8.0,
        position_limit: 5
      }
    },
    {
      id: 'strategy_2',
      name: 'Options Mean Reversion',
      description: 'Statistical arbitrage on NIFTY options',
      status: 'active',
      type: 'mean_reversion',
      allocation: 300000,
      current_pnl: -2100,
      current_pnl_percent: -0.7,
      positions_count: 2,
      last_signal: '2025-08-20T09:45:00Z',
      created_at: '2025-08-10T09:00:00Z',
      parameters: {
        z_score_threshold: 2.0,
        lookback_days: 30,
        position_size: 0.1,
        stop_loss: 5.0
      },
      risk_limits: {
        max_position_size: 75000,
        max_daily_loss: 10000,
        max_drawdown: 10.0,
        position_limit: 4
      }
    }
  ]);

  const [selectedStrategy, setSelectedStrategy] = useState<string>('strategy_1');
  const [signals, setSignals] = useState<StrategySignal[]>([]);
  const [executionMetrics, setExecutionMetrics] = useState<ExecutionMetrics>({
    total_signals: 45,
    executed_signals: 42,
    execution_rate: 93.3,
    avg_slippage: 0.025,
    avg_execution_time: 1.2,
    rejected_count: 3
  });

  const [autoExecution, setAutoExecution] = useState<Record<string, boolean>>({
    strategy_1: true,
    strategy_2: false
  });

  // Portfolio data state
  const [strategyPerformance, setStrategyPerformance] = useState<StrategyPerformance[]>([]);
  const [positions, setPositions] = useState<Position[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);

  // Fetch strategy and portfolio data
  const fetchStrategyData = async () => {
    setLoading(true);
    try {
      const [performance, positionsData, ordersData] = await Promise.all([
        // TODO: Implement getStrategyPerformance in tradingApi
        Promise.resolve([]), // tradingApi.getStrategyPerformance(selectedStrategy),
        tradingApi.getPositions(),
        tradingApi.getOrders()
      ]);
      
      setStrategyPerformance(performance);
      setPositions(positionsData.net || []);
      setOrders(ordersData);
    } catch (error) {
      console.error('Error fetching strategy data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Refresh functions
  const refetchPerformance = () => fetchStrategyData();
  const refetchPositions = () => fetchStrategyData();
  const refetchOrders = () => fetchStrategyData();

  // Auto-refresh data every 5 seconds
  useEffect(() => {
    fetchStrategyData();
    const interval = setInterval(fetchStrategyData, 5000);
    return () => clearInterval(interval);
  }, [selectedStrategy]);

  // Simulate real-time signals
  useEffect(() => {
    const interval = setInterval(() => {
      // Simulate new signal generation
      if (Math.random() > 0.8) { // 20% chance every interval
        const newSignal: StrategySignal = {
          id: `signal_${Date.now()}`,
          strategy_id: selectedStrategy,
          timestamp: new Date().toISOString(),
          action: Math.random() > 0.5 ? 'BUY' : 'SELL',
          instrument: 'NIFTY25AUG24500CE',
          quantity: Math.floor(Math.random() * 100) + 25,
          price: 24500 + (Math.random() - 0.5) * 200,
          confidence: 0.6 + Math.random() * 0.3,
          reasoning: 'ML model detected strong momentum pattern',
          status: 'pending'
        };
        setSignals(prev => [newSignal, ...prev.slice(0, 19)]); // Keep last 20 signals
      }
    }, 15000); // Every 15 seconds

    return () => clearInterval(interval);
  }, [selectedStrategy]);

  const handleStrategyAction = useCallback((strategyId: string, action: 'start' | 'pause' | 'stop') => {
    setStrategies(prev => 
      prev.map(strategy => 
        strategy.id === strategyId 
          ? { ...strategy, status: action === 'start' ? 'active' : action === 'pause' ? 'paused' : 'stopped' }
          : strategy
      )
    );
  }, []);

  const handleSignalAction = useCallback((signalId: string, action: 'execute' | 'reject') => {
    setSignals(prev => 
      prev.map(signal => 
        signal.id === signalId 
          ? { ...signal, status: action === 'execute' ? 'executed' : 'rejected' }
          : signal
      )
    );

    // Update execution metrics
    if (action === 'execute') {
      setExecutionMetrics(prev => ({
        ...prev,
        executed_signals: prev.executed_signals + 1,
        execution_rate: ((prev.executed_signals + 1) / prev.total_signals) * 100
      }));
    } else {
      setExecutionMetrics(prev => ({
        ...prev,
        rejected_count: prev.rejected_count + 1
      }));
    }
  }, []);

  const toggleAutoExecution = useCallback((strategyId: string) => {
    setAutoExecution(prev => ({
      ...prev,
      [strategyId]: !prev[strategyId]
    }));
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'text-green-600 bg-green-100';
      case 'paused': return 'text-yellow-600 bg-yellow-100';
      case 'stopped': return 'text-gray-600 bg-gray-100';
      case 'error': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getPnLColor = (pnl: number) => {
    return pnl >= 0 ? 'text-green-600' : 'text-red-600';
  };

  const getCurrentStrategy = () => {
    return strategies.find(s => s.id === selectedStrategy);
  };

  const refreshAllData = () => {
    refetchPerformance();
    refetchPositions();
    refetchOrders();
  };

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Live Strategy Manager</h1>
          <p className="text-gray-600">Real-time strategy execution and monitoring</p>
        </div>
        <Button onClick={refreshAllData}>
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh All
        </Button>
      </div>

      {/* Strategy Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {strategies.map((strategy) => (
          <Card key={strategy.id} className={`cursor-pointer transition-all ${selectedStrategy === strategy.id ? 'ring-2 ring-blue-500' : ''}`}
                onClick={() => setSelectedStrategy(strategy.id)}>
            <CardContent className="p-4">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-semibold text-sm">{strategy.name}</h3>
                <Badge className={getStatusColor(strategy.status)}>
                  {strategy.status}
                </Badge>
              </div>
              <div className="space-y-1">
                <div className={`text-lg font-bold ${getPnLColor(strategy.current_pnl)}`}>
                  ₹{strategy.current_pnl.toLocaleString()}
                </div>
                <div className={`text-sm ${getPnLColor(strategy.current_pnl)}`}>
                  {strategy.current_pnl_percent > 0 ? '+' : ''}{strategy.current_pnl_percent.toFixed(2)}%
                </div>
                <div className="text-xs text-gray-500">
                  {strategy.positions_count} positions
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Main Strategy Management */}
      {getCurrentStrategy() && (
        <Tabs defaultValue="monitoring" className="space-y-4">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="monitoring">Live Monitoring</TabsTrigger>
            <TabsTrigger value="signals">Signals</TabsTrigger>
            <TabsTrigger value="execution">Execution</TabsTrigger>
            <TabsTrigger value="settings">Settings</TabsTrigger>
          </TabsList>

          {/* Live Monitoring Tab */}
          <TabsContent value="monitoring" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Strategy Controls */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span className="flex items-center gap-2">
                      <Activity className="h-5 w-5" />
                      {getCurrentStrategy()!.name}
                    </span>
                    <Badge className={getStatusColor(getCurrentStrategy()!.status)}>
                      {getCurrentStrategy()!.status}
                    </Badge>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex gap-2">
                    <Button 
                      size="sm" 
                      onClick={() => handleStrategyAction(selectedStrategy, 'start')}
                      disabled={getCurrentStrategy()!.status === 'active'}
                    >
                      <Play className="h-4 w-4 mr-1" />
                      Start
                    </Button>
                    <Button 
                      size="sm" 
                      variant="outline"
                      onClick={() => handleStrategyAction(selectedStrategy, 'pause')}
                      disabled={getCurrentStrategy()!.status !== 'active'}
                    >
                      <Pause className="h-4 w-4 mr-1" />
                      Pause
                    </Button>
                    <Button 
                      size="sm" 
                      variant="destructive"
                      onClick={() => handleStrategyAction(selectedStrategy, 'stop')}
                    >
                      <Square className="h-4 w-4 mr-1" />
                      Stop
                    </Button>
                  </div>

                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">Allocation:</span>
                      <span className="font-medium">₹{getCurrentStrategy()!.allocation.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">Active Positions:</span>
                      <span className="font-medium">{getCurrentStrategy()!.positions_count}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">Last Signal:</span>
                      <span className="font-medium text-xs">{new Date(getCurrentStrategy()!.last_signal).toLocaleTimeString()}</span>
                    </div>
                  </div>

                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Auto Execution:</span>
                    <Button
                      size="sm"
                      variant={autoExecution[selectedStrategy] ? "default" : "outline"}
                      onClick={() => toggleAutoExecution(selectedStrategy)}
                    >
                      {autoExecution[selectedStrategy] ? 'Enabled' : 'Disabled'}
                    </Button>
                  </div>
                </CardContent>
              </Card>

              {/* Performance Metrics */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <BarChart3 className="h-5 w-5" />
                    Performance Metrics
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <div className="text-sm text-gray-600">Today's P&L</div>
                        <div className={`text-xl font-bold ${getPnLColor(getCurrentStrategy()!.current_pnl)}`}>
                          ₹{getCurrentStrategy()!.current_pnl.toLocaleString()}
                        </div>
                      </div>
                      <div>
                        <div className="text-sm text-gray-600">Return %</div>
                        <div className={`text-xl font-bold ${getPnLColor(getCurrentStrategy()!.current_pnl)}`}>
                          {getCurrentStrategy()!.current_pnl_percent > 0 ? '+' : ''}{getCurrentStrategy()!.current_pnl_percent.toFixed(2)}%
                        </div>
                      </div>
                    </div>

                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span>Daily Limit Usage:</span>
                        <span>{Math.abs(getCurrentStrategy()!.current_pnl / getCurrentStrategy()!.risk_limits.max_daily_loss * 100).toFixed(1)}%</span>
                      </div>
                      <Progress value={Math.min(100, Math.abs(getCurrentStrategy()!.current_pnl / getCurrentStrategy()!.risk_limits.max_daily_loss * 100))} />
                    </div>

                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span>Position Limit:</span>
                        <span>{getCurrentStrategy()!.positions_count}/{getCurrentStrategy()!.risk_limits.position_limit}</span>
                      </div>
                      <Progress value={(getCurrentStrategy()!.positions_count / getCurrentStrategy()!.risk_limits.position_limit) * 100} />
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Risk Alerts */}
            {Math.abs(getCurrentStrategy()!.current_pnl) > getCurrentStrategy()!.risk_limits.max_daily_loss * 0.8 && (
              <Alert>
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>
                  <strong>Risk Warning:</strong> Strategy approaching daily loss limit. 
                  Current loss: ₹{Math.abs(getCurrentStrategy()!.current_pnl).toLocaleString()}, 
                  Limit: ₹{getCurrentStrategy()!.risk_limits.max_daily_loss.toLocaleString()}
                </AlertDescription>
              </Alert>
            )}
          </TabsContent>

          {/* Signals Tab */}
          <TabsContent value="signals" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Zap className="h-5 w-5" />
                  Recent Signals
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {signals.length === 0 ? (
                    <div className="text-center text-gray-500 py-8">
                      No signals generated yet. Waiting for strategy signals...
                    </div>
                  ) : (
                    signals.map((signal) => (
                      <div key={signal.id} className="border rounded-lg p-4">
                        <div className="flex justify-between items-start mb-2">
                          <div className="flex items-center gap-2">
                            <Badge variant={signal.action === 'BUY' ? "default" : "destructive"}>
                              {signal.action}
                            </Badge>
                            <span className="font-medium">{signal.instrument}</span>
                            <span className="text-sm text-gray-600">Qty: {signal.quantity}</span>
                          </div>
                          <div className="flex items-center gap-2">
                            <Badge variant="outline">
                              {(signal.confidence * 100).toFixed(0)}% conf.
                            </Badge>
                            <Badge className={getStatusColor(signal.status)}>
                              {signal.status}
                            </Badge>
                          </div>
                        </div>
                        
                        <div className="text-sm text-gray-600 mb-2">
                          Price: ₹{signal.price.toFixed(2)} | 
                          Time: {new Date(signal.timestamp).toLocaleTimeString()}
                        </div>
                        
                        <div className="text-sm mb-3">{signal.reasoning}</div>
                        
                        {signal.status === 'pending' && (
                          <div className="flex gap-2">
                            <Button 
                              size="sm" 
                              onClick={() => handleSignalAction(signal.id, 'execute')}
                            >
                              <CheckCircle className="h-4 w-4 mr-1" />
                              Execute
                            </Button>
                            <Button 
                              size="sm" 
                              variant="outline"
                              onClick={() => handleSignalAction(signal.id, 'reject')}
                            >
                              Reject
                            </Button>
                          </div>
                        )}
                      </div>
                    ))
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Execution Tab */}
          <TabsContent value="execution" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Target className="h-5 w-5" />
                  Execution Metrics
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-6">
                  <div>
                    <div className="text-sm text-gray-600">Execution Rate</div>
                    <div className="text-2xl font-bold">{executionMetrics.execution_rate.toFixed(1)}%</div>
                    <div className="text-sm text-gray-500">
                      {executionMetrics.executed_signals}/{executionMetrics.total_signals} signals
                    </div>
                  </div>
                  
                  <div>
                    <div className="text-sm text-gray-600">Avg Slippage</div>
                    <div className="text-2xl font-bold">{(executionMetrics.avg_slippage * 100).toFixed(2)}%</div>
                    <div className="text-sm text-gray-500">Better than target</div>
                  </div>
                  
                  <div>
                    <div className="text-sm text-gray-600">Avg Execution Time</div>
                    <div className="text-2xl font-bold">{executionMetrics.avg_execution_time.toFixed(1)}s</div>
                    <div className="text-sm text-gray-500">Real-time execution</div>
                  </div>
                </div>

                <div className="mt-6">
                  <h4 className="font-semibold mb-3">Execution Quality</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Execution Success Rate:</span>
                      <span className="text-green-600">{executionMetrics.execution_rate.toFixed(1)}%</span>
                    </div>
                    <Progress value={executionMetrics.execution_rate} className="h-2" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Settings Tab */}
          <TabsContent value="settings" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Strategy Parameters */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Settings className="h-5 w-5" />
                    Strategy Parameters
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  {Object.entries(getCurrentStrategy()!.parameters).map(([key, value]) => (
                    <div key={key}>
                      <Label>{key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}</Label>
                      <Input
                        type="number"
                        value={value}
                        onChange={(e) => {
                          setStrategies(prev => 
                            prev.map(strategy => 
                              strategy.id === selectedStrategy 
                                ? {
                                    ...strategy,
                                    parameters: {
                                      ...strategy.parameters,
                                      [key]: parseFloat(e.target.value)
                                    }
                                  }
                                : strategy
                            )
                          );
                        }}
                        step="0.1"
                      />
                    </div>
                  ))}
                </CardContent>
              </Card>

              {/* Risk Limits */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <AlertTriangle className="h-5 w-5" />
                    Risk Limits
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  {Object.entries(getCurrentStrategy()!.risk_limits).map(([key, value]) => (
                    <div key={key}>
                      <Label>{key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}</Label>
                      <Input
                        type="number"
                        value={value}
                        onChange={(e) => {
                          setStrategies(prev => 
                            prev.map(strategy => 
                              strategy.id === selectedStrategy 
                                ? {
                                    ...strategy,
                                    risk_limits: {
                                      ...strategy.risk_limits,
                                      [key]: parseFloat(e.target.value)
                                    }
                                  }
                                : strategy
                            )
                          );
                        }}
                        step={key.includes('percent') || key.includes('drawdown') ? "0.1" : "1000"}
                      />
                    </div>
                  ))}
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      )}
    </div>
  );
};

export default LiveStrategyManager;
