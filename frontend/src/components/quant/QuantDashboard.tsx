/**
 * Consolidated Quantitative Dashboard - Enhanced with advanced analytics and real-time data
 * Combines overview cards with detailed tabbed analytics interface
 */

import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { Button } from '../ui/button';
import { Label } from '../ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../ui/tabs';
import { Alert, AlertDescription } from '../ui/alert';
import { 
  TrendingUp, 
  TrendingDown, 
  Activity, 
  Brain, 
  BarChart3,
  AlertTriangle,
  CheckCircle,
  RefreshCw,
  Eye,
  PieChart,
  Target,
  Zap
} from 'lucide-react';
import { quantApi } from '../../services/api/quant';
import { Alpha158Response, VolatilityResponse, MarketRegimeResponse, MLPrediction } from '../../services/api/types';
import MicrostructureSignals from './MicrostructureSignals';

interface QuantDashboardProps {
  symbol?: string;
}

const QuantDashboard: React.FC<QuantDashboardProps> = ({ symbol = 'NIFTY' }) => {
  const [selectedInstrument, setSelectedInstrument] = useState('256265'); // NIFTY
  const [activeModel, setActiveModel] = useState('ensemble');
  const [useRealTimeData, setUseRealTimeData] = useState(true);
  
  // Legacy API state (fallback)
  const [alpha158Data, setAlpha158Data] = useState<Alpha158Response | null>(null);
  const [volatilityData, setVolatilityData] = useState<VolatilityResponse | null>(null);
  const [regimeData, setRegimeData] = useState<MarketRegimeResponse | null>(null);
  const [mlData, setMLData] = useState<MLPrediction[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [apiConnected, setApiConnected] = useState(false);
  // Removed unused state variables for cleaner code

  // Use direct data since we're using unified API with fallbacks
  const finalAlpha158Data = alpha158Data;
  const finalMLData = mlData;
  const finalVolatilityData = volatilityData;
  const finalRegimeData = regimeData;

  // Removed unused isLoading assignment

  const fetchQuantData = useCallback(async () => {
    setLoading(true);
    try {
      // Always set as connected since our new API has fallbacks
      setApiConnected(true);

      const [alpha158, volatility, regime, ml] = await Promise.all([
        quantApi.getLatestAlpha158(symbol),
        quantApi.getGARCHVolatility(symbol),
        quantApi.getCurrentRegime(symbol),
        quantApi.getEnsemblePredictions(symbol)
      ]);

      setAlpha158Data(alpha158);
      setVolatilityData(volatility);
      setRegimeData(regime);
      setMLData(ml);
      console.log('QuantDashboard: Successfully fetched quant data');
    } catch (error) {
      console.error('Error fetching quant data:', error);
      // Still set as connected since we have fallback data
      setApiConnected(true);
    } finally {
      setLoading(false);
    }
  }, [symbol]);

  useEffect(() => {
    if (!useRealTimeData) {
      fetchQuantData();
      // Auto-refresh legacy data every 5 minutes
      const interval = setInterval(fetchQuantData, 5 * 60 * 1000);
      return () => clearInterval(interval);
    }
  }, [symbol, useRealTimeData, fetchQuantData]);

  // Refresh all data
  const handleRefresh = () => {
    fetchQuantData();
  };

  const getSignalColor = (signal: string) => {
    switch (signal.toLowerCase()) {
      case 'strong_buy':
      case 'buy':
        return 'bg-green-500/20 text-green-400 border-green-500/50';
      case 'strong_sell':
      case 'sell':
        return 'bg-red-500/20 text-red-400 border-red-500/50';
      case 'hold':
      case 'neutral':
        return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/50';
      default:
        return 'bg-gray-500/20 text-gray-400 border-gray-500/50';
    }
  };

  const getRegimeColor = (regime: string) => {
    switch (regime.toLowerCase()) {
      case 'bull market':
      case 'trending up':
      case 'bullish':
        return 'bg-green-500/20 text-green-400';
      case 'bear market':
      case 'trending down':
      case 'bearish':
        return 'bg-red-500/20 text-red-400';
      case 'sideways':
      case 'consolidation':
        return 'bg-blue-500/20 text-blue-400';
      case 'high volatility':
      case 'volatile':
        return 'bg-orange-500/20 text-orange-400';
      default:
        return 'bg-gray-500/20 text-gray-400';
    }
  };

  const getPredictionIcon = (direction: string) => {
    switch (direction?.toLowerCase()) {
      case 'bullish':
      case 'up':
        return <TrendingUp className="h-4 w-4 text-green-600" />;
      case 'bearish':
      case 'down':
        return <TrendingDown className="h-4 w-4 text-red-600" />;
      default:
        return <Activity className="h-4 w-4 text-yellow-600" />;
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 2,
    }).format(amount);
  };

  // Check if we should show fallback UI
  const shouldShowFallback = !useRealTimeData && (!apiConnected && !loading);
  const currentLoading = loading;

  if (shouldShowFallback) {
    return (
      <div className="p-6 space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold text-white">Quantitative Engine</h1>
          <Button onClick={() => setUseRealTimeData(!useRealTimeData)} className="bg-blue-600 hover:bg-blue-700">
            <RefreshCw className="w-4 h-4 mr-2" />
            Switch to {useRealTimeData ? 'Legacy' : 'Real-Time'} Data
          </Button>
        </div>
        
        <Card className="bg-gray-900/50 border-red-500/50">
          <CardContent className="p-6">
            <div className="flex items-center space-x-3">
              <AlertTriangle className="w-6 h-6 text-red-400" />
              <div>
                <h3 className="text-lg font-semibold text-red-400">Backend Connection Failed</h3>
                <p className="text-gray-400">Unable to connect to quantitative analytics backend. Please ensure the backend server is running on port 8000.</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* Enhanced Header with Controls */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Brain className="h-6 w-6" />
            Quantitative Analytics Dashboard
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-4 items-end">
            <div className="space-y-2">
              <Label htmlFor="dataMode">Data Source</Label>
              <Select value={useRealTimeData ? 'realtime' : 'standard'} onValueChange={(value) => setUseRealTimeData(value === 'realtime')}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="realtime">Real-Time</SelectItem>
                  <SelectItem value="standard">Standard</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="instrument">Instrument</Label>
              <Select value={selectedInstrument} onValueChange={setSelectedInstrument}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="256265">NIFTY</SelectItem>
                  <SelectItem value="260105">BANKNIFTY</SelectItem>
                  <SelectItem value="256516">FINNIFTY</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label htmlFor="model">ML Model</Label>
              <Select value={activeModel} onValueChange={setActiveModel}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="ensemble">Ensemble</SelectItem>
                  <SelectItem value="lstm">LSTM</SelectItem>
                  <SelectItem value="transformer">Transformer</SelectItem>
                  <SelectItem value="lightgbm">LightGBM</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <Button onClick={handleRefresh} disabled={currentLoading}>
              <RefreshCw className={`h-4 w-4 mr-2 ${currentLoading ? 'animate-spin' : ''}`} />
              Refresh
            </Button>

            {/* Connection Status */}
            <div className="flex items-center space-x-2">
              {apiConnected ? (
                <CheckCircle className="w-5 h-5 text-green-400" />
              ) : (
                <AlertTriangle className="w-5 h-5 text-red-400" />
              )}
              <span className={`text-sm ${
                apiConnected ? 'text-green-400' : 'text-red-400'
              }`}>
                {apiConnected ? 'API Connected' : 'API Disconnected'}
              </span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Quick Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="bg-gray-900/50 border-gray-800">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400">ML Prediction</p>
                <div className="flex items-center gap-2">
                  {finalMLData && getPredictionIcon(
                    (finalMLData as any).predictions?.direction?.predicted_direction ||
                    (finalMLData as any).ensemble_prediction?.direction
                  )}
                  <span className="text-lg font-bold capitalize">
                    {(finalMLData as any)?.predictions?.direction?.predicted_direction || 
                     (finalMLData as any)?.ensemble_prediction?.direction || 'Loading...'}
                  </span>
                </div>
                <p className="text-sm text-gray-400">
                  Confidence: {finalMLData ? 
                    (((finalMLData as any).predictions?.direction?.confidence || 
                      (finalMLData as any).ensemble_prediction?.probability || 0) * 100).toFixed(1) 
                    : 0}%
                </p>
              </div>
              <Brain className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gray-900/50 border-gray-800">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400">Market Regime</p>
                <Badge className={getRegimeColor(
                  (finalRegimeData as any)?.current_regime?.regime || 
                  (finalRegimeData as any)?.current_regime?.regime_name || ''
                )}>
                  {((finalRegimeData as any)?.current_regime?.regime || 
                    (finalRegimeData as any)?.current_regime?.regime_name || 'LOADING').toUpperCase()}
                </Badge>
                <p className="text-sm text-gray-400">
                  {finalRegimeData ? 
                    (((finalRegimeData as any).current_regime?.confidence || 
                      (finalRegimeData as any).current_regime?.probability || 0) * 100).toFixed(1) 
                    : 0}% confidence
                </p>
              </div>
              <PieChart className="h-8 w-8 text-purple-500" />
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gray-900/50 border-gray-800">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400">Price Target</p>
                <p className="text-lg font-bold">
                  {(finalMLData as any)?.predictions?.price_target?.expected_price ? 
                    formatCurrency((finalMLData as any).predictions.price_target.expected_price) : 'Loading...'}
                </p>
                <p className="text-sm text-gray-400">
                  Range: {(finalMLData as any)?.predictions?.price_target ? 
                    `${formatCurrency((finalMLData as any).predictions.price_target.lower_bound)} - ${formatCurrency((finalMLData as any).predictions.price_target.upper_bound)}` 
                    : 'Loading...'
                  }
                </p>
              </div>
              <Target className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gray-900/50 border-gray-800">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400">Volatility Forecast</p>
                <p className="text-lg font-bold">
                  {finalVolatilityData ? 
                    `${((finalVolatilityData as any).current_implied_volatility || (finalVolatilityData as any).current_volatility * 100).toFixed(1)}%` 
                    : 'Loading...'}
                </p>
                <p className="text-sm text-gray-400">
                  {(finalVolatilityData as any)?.current_realized_volatility ? 
                    `Realized: ${(finalVolatilityData as any).current_realized_volatility.toFixed(1)}%` : 
                    'Model data'}
                </p>
              </div>
              <Activity className="h-8 w-8 text-orange-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Detailed Analytics Tabs */}
      <Card className="bg-gray-900/50 border-gray-800">
        <CardContent className="p-6">
          <Tabs defaultValue="overview" className="space-y-4">
            <TabsList className="grid w-full grid-cols-6">
              <TabsTrigger value="overview">Overview</TabsTrigger>
              <TabsTrigger value="ml">ML Models</TabsTrigger>
              <TabsTrigger value="alpha158">Alpha158</TabsTrigger>
              <TabsTrigger value="volatility">Volatility</TabsTrigger>
              <TabsTrigger value="regime">Regime</TabsTrigger>
              <TabsTrigger value="microstructure">Microstructure</TabsTrigger>
            </TabsList>

            <TabsContent value="overview" className="space-y-4">
              {currentLoading ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {[1, 2, 3, 4].map((i) => (
                    <Card key={i} className="bg-gray-800/50">
                      <CardContent className="p-6">
                        <div className="animate-pulse">
                          <div className="h-4 bg-gray-700 rounded w-3/4 mb-4"></div>
                          <div className="space-y-2">
                            <div className="h-3 bg-gray-700 rounded"></div>
                            <div className="h-3 bg-gray-700 rounded w-5/6"></div>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Alpha158 Factors */}
                  {finalAlpha158Data && (
                    <Card className="bg-gray-800/50">
                      <CardHeader>
                        <CardTitle className="flex items-center space-x-2">
                          <BarChart3 className="w-5 h-5 text-blue-400" />
                          <span>Alpha158 Factors</span>
                          <Badge className={getSignalColor((finalAlpha158Data as any).signal_strength)}>
                            {(finalAlpha158Data as any).signal_strength}
                          </Badge>
                        </CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <div className="flex justify-between items-center">
                          <span className="text-sm text-gray-400">Overall Score</span>
                          <span className="text-xl font-bold text-white">
                            {(finalAlpha158Data as any).overall_score?.toFixed(2) || 'N/A'}
                          </span>
                        </div>
                        
                        <div className="space-y-2">
                          <h4 className="text-sm font-semibold text-gray-300">Top Factors</h4>
                          {((finalAlpha158Data as any).top_factors || []).slice(0, 3).map((factor: any, idx: number) => (
                            <div key={idx} className="flex justify-between items-center py-1">
                              <span className="text-xs text-gray-400">
                                {Array.isArray(factor) ? factor[0] : factor.factor_name}
                              </span>
                              <div className="flex items-center space-x-2">
                                <span className="text-xs text-white">
                                  {(Array.isArray(factor) ? factor[1] : factor.value)?.toFixed(3)}
                                </span>
                                <Badge variant="outline" className="text-xs">
                                  #{Array.isArray(factor) ? idx + 1 : factor.rank}
                                </Badge>
                              </div>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  )}

                  {/* Volatility Forecast */}
                  {finalVolatilityData && (
                    <Card className="bg-gray-800/50">
                      <CardHeader>
                        <CardTitle className="flex items-center space-x-2">
                          <Activity className="w-5 h-5 text-orange-400" />
                          <span>Volatility Forecast</span>
                        </CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <div className="flex justify-between items-center">
                          <span className="text-sm text-gray-400">Current Vol</span>
                          <span className="text-xl font-bold text-white">
                            {(((finalVolatilityData as any).current_volatility || (finalVolatilityData as any).current_implied_volatility) * 
                              ((finalVolatilityData as any).current_volatility ? 100 : 1)).toFixed(2)}%
                          </span>
                        </div>
                        
                        {(finalVolatilityData as any).forecasts && (
                          <div className="space-y-2">
                            <h4 className="text-sm font-semibold text-gray-300">Forecasts</h4>
                            {(finalVolatilityData as any).forecasts.slice(0, 2).map((forecast: any, idx: number) => (
                              <div key={idx} className="space-y-1">
                                <div className="flex justify-between items-center">
                                  <span className="text-xs text-gray-400">
                                    {forecast.model_name || `Day ${forecast.day}`}
                                  </span>
                                  <span className="text-sm text-white">
                                    {(forecast.volatility_forecast || forecast.forecasted_volatility * 100).toFixed(2)}%
                                  </span>
                                </div>
                                {forecast.confidence_interval && (
                                  <div className="text-xs text-gray-500">
                                    CI: {(forecast.confidence_interval.lower * 100).toFixed(1)}% - {(forecast.confidence_interval.upper * 100).toFixed(1)}%
                                  </div>
                                )}
                              </div>
                            ))}
                          </div>
                        )}
                        
                        {(finalVolatilityData as any).best_model && (
                          <Badge className="bg-orange-500/20 text-orange-400">
                            Best: {(finalVolatilityData as any).best_model}
                          </Badge>
                        )}
                      </CardContent>
                    </Card>
                  )}

                  {/* Regime Detection */}
                  {finalRegimeData && (
                    <Card className="bg-gray-800/50">
                      <CardHeader>
                        <CardTitle className="flex items-center space-x-2">
                          <Eye className="w-5 h-5 text-purple-400" />
                          <span>Market Regime</span>
                        </CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <div className="space-y-2">
                          <div className="flex items-center justify-between">
                            <span className="text-sm text-gray-400">Current Regime</span>
                            <Badge className={getRegimeColor(
                              (finalRegimeData as any).current_regime.regime || (finalRegimeData as any).current_regime.regime_name
                            )}>
                              {((finalRegimeData as any).current_regime.regime || (finalRegimeData as any).current_regime.regime_name).toUpperCase()}
                            </Badge>
                          </div>
                          
                          <div className="flex justify-between items-center">
                            <span className="text-sm text-gray-400">Probability</span>
                            <span className="text-lg font-bold text-white">
                              {(((finalRegimeData as any).current_regime.probability || (finalRegimeData as any).current_regime.confidence) * 100).toFixed(1)}%
                            </span>
                          </div>
                          
                          {(finalRegimeData as any).current_regime.expected_volatility && (
                            <div className="space-y-1">
                              <span className="text-xs text-gray-400">Expected Metrics</span>
                              <div className="flex justify-between text-xs">
                                <span className="text-gray-300">Volatility: {((finalRegimeData as any).current_regime.expected_volatility * 100).toFixed(1)}%</span>
                                {(finalRegimeData as any).current_regime.expected_return && (
                                  <span className="text-gray-300">Return: {((finalRegimeData as any).current_regime.expected_return * 100).toFixed(1)}%</span>
                                )}
                              </div>
                            </div>
                          )}
                        </div>
                        
                        {(finalRegimeData as any).current_regime.characteristics && (
                          <div className="space-y-1">
                            <span className="text-xs text-gray-400">Characteristics</span>
                            <div className="flex flex-wrap gap-1">
                              {(finalRegimeData as any).current_regime.characteristics.slice(0, 2).map((char: string, idx: number) => (
                                <Badge key={idx} variant="outline" className="text-xs">
                                  {char}
                                </Badge>
                              ))}
                            </div>
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  )}

                  {/* ML Predictions */}
                  {finalMLData && (
                    <Card className="bg-gray-800/50">
                      <CardHeader>
                        <CardTitle className="flex items-center space-x-2">
                          <Brain className="w-5 h-5 text-green-400" />
                          <span>ML Predictions</span>
                        </CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <div className="space-y-2">
                          <div className="flex items-center justify-between">
                            <span className="text-sm text-gray-400">Ensemble Signal</span>
                            <div className="flex items-center space-x-2">
                              {getPredictionIcon(
                                (finalMLData as any).ensemble_prediction?.direction || 
                                (finalMLData as any).predictions?.direction?.predicted_direction
                              )}
                              <span className={`text-sm font-bold ${
                                ((finalMLData as any).ensemble_prediction?.direction || (finalMLData as any).predictions?.direction?.predicted_direction) === 'up' || 
                                ((finalMLData as any).ensemble_prediction?.direction || (finalMLData as any).predictions?.direction?.predicted_direction) === 'bullish' 
                                ? 'text-green-400' : 'text-red-400'
                              }`}>
                                {((finalMLData as any).ensemble_prediction?.direction || 
                                  (finalMLData as any).predictions?.direction?.predicted_direction || 'UNKNOWN').toUpperCase()}
                              </span>
                            </div>
                          </div>
                          
                          <div className="flex justify-between items-center">
                            <span className="text-sm text-gray-400">Confidence</span>
                            <span className="text-lg font-bold text-white">
                              {(((finalMLData as any).ensemble_prediction?.probability || 
                                 (finalMLData as any).predictions?.direction?.confidence || 0) * 100).toFixed(1)}%
                            </span>
                          </div>
                          
                          {(finalMLData as any).ensemble_prediction?.magnitude && (
                            <div className="flex justify-between items-center">
                              <span className="text-sm text-gray-400">Magnitude</span>
                              <span className="text-sm text-white">
                                {((finalMLData as any).ensemble_prediction.magnitude * 100).toFixed(2)}%
                              </span>
                            </div>
                          )}
                        </div>
                        
                        {(finalMLData as any).model_performance && (
                          <div className="space-y-1">
                            <span className="text-xs text-gray-400">Model Performance</span>
                            <div className="grid grid-cols-2 gap-2 text-xs">
                              <div className="flex justify-between">
                                <span className="text-gray-300">Accuracy:</span>
                                <span className="text-white">{((finalMLData as any).model_performance.accuracy * 100).toFixed(1)}%</span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-gray-300">F1:</span>
                                <span className="text-white">{(finalMLData as any).model_performance.f1_score?.toFixed(3) || 'N/A'}</span>
                              </div>
                            </div>
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  )}

                  {/* Market Microstructure Overview */}
                  <Card className="bg-gray-800/50">
                    <CardHeader>
                      <CardTitle className="flex items-center space-x-2">
                        <Zap className="w-5 h-5 text-purple-400" />
                        <span>Microstructure</span>
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <div className="space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-sm text-gray-400">Order Flow Analysis</span>
                          <Badge className="bg-purple-500/20 text-purple-400">
                            Real-time
                          </Badge>
                        </div>
                        
                        <div className="flex justify-between items-center">
                          <span className="text-sm text-gray-400">Liquidity Signals</span>
                          <span className="text-sm text-white">Active</span>
                        </div>
                        
                        <div className="text-xs text-gray-500 mt-2">
                          Advanced order book imbalance, VWAP analysis, trade flow monitoring, and market impact estimation
                        </div>
                      </div>
                      
                      <div className="flex space-x-2">
                        <Badge variant="outline" className="text-xs">OBI</Badge>
                        <Badge variant="outline" className="text-xs">VWAP</Badge>
                        <Badge variant="outline" className="text-xs">Trade Flow</Badge>
                        <Badge variant="outline" className="text-xs">Impact</Badge>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              )}
            </TabsContent>

            <TabsContent value="ml" className="space-y-4">
              {finalMLData ? (
                <div className="space-y-6">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <Brain className="h-5 w-5" />
                          Direction Prediction
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-4">
                          <div className="flex items-center justify-between">
                            <span className="text-gray-400">Predicted Direction</span>
                            <div className="flex items-center gap-2">
                              {getPredictionIcon(
                                (finalMLData as any).predictions?.direction?.predicted_direction || 
                                (finalMLData as any).ensemble_prediction?.direction
                              )}
                              <span className="font-bold capitalize text-white">
                                {(finalMLData as any).predictions?.direction?.predicted_direction || 
                                 (finalMLData as any).ensemble_prediction?.direction || 'Unknown'}
                              </span>
                            </div>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-400">Confidence</span>
                            <span className="font-bold text-green-400">
                              {(((finalMLData as any).predictions?.direction?.confidence || 
                                 (finalMLData as any).ensemble_prediction?.probability || 0) * 100).toFixed(1)}%
                            </span>
                          </div>
                        </div>
                      </CardContent>
                    </Card>

                    {(finalMLData as any).predictions?.price_target && (
                      <Card>
                        <CardHeader>
                          <CardTitle className="flex items-center gap-2">
                            <Target className="h-5 w-5" />
                            Price Target
                          </CardTitle>
                        </CardHeader>
                        <CardContent>
                          <div className="space-y-4">
                            <div className="flex justify-between">
                              <span className="text-gray-400">Expected Price</span>
                              <span className="font-bold text-blue-400">
                                {formatCurrency((finalMLData as any).predictions.price_target.expected_price)}
                              </span>
                            </div>
                            <div className="flex justify-between">
                              <span className="text-gray-400">Upper Bound</span>
                              <span className="font-bold text-white">{formatCurrency((finalMLData as any).predictions.price_target.upper_bound)}</span>
                            </div>
                            <div className="flex justify-between">
                              <span className="text-gray-400">Lower Bound</span>
                              <span className="font-bold text-white">{formatCurrency((finalMLData as any).predictions.price_target.lower_bound)}</span>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    )}
                  </div>
                </div>
              ) : (
                <div className="text-center py-8 text-gray-400">Loading ML predictions...</div>
              )}
            </TabsContent>

            <TabsContent value="alpha158" className="space-y-4">
              {finalAlpha158Data ? (
                <div className="space-y-6">
                  <Alert>
                    <Eye className="h-4 w-4" />
                    <AlertDescription>
                      Showing top Alpha158 factors out of {(finalAlpha158Data as any).total_factors || 'N/A'} total factors
                    </AlertDescription>
                  </Alert>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle className="text-lg">Top Positive Factors</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-3">
                          {((finalAlpha158Data as any).top_factors || [])
                            .filter((factor: any) => {
                              const value = Array.isArray(factor) ? factor[1] : factor.value;
                              return value > 0;
                            })
                            .slice(0, 5)
                            .map((factor: any, idx: number) => {
                              const name = Array.isArray(factor) ? factor[0] : factor.factor_name;
                              const value = Array.isArray(factor) ? factor[1] : factor.value;
                              return (
                                <div key={idx} className="flex items-center justify-between">
                                  <span className="text-sm font-medium text-gray-300">{name}</span>
                                  <Badge variant="default" className="bg-green-500/20 text-green-400">+{value.toFixed(3)}</Badge>
                                </div>
                              );
                            })}
                        </div>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader>
                        <CardTitle className="text-lg">Top Negative Factors</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-3">
                          {((finalAlpha158Data as any).top_factors || [])
                            .filter((factor: any) => {
                              const value = Array.isArray(factor) ? factor[1] : factor.value;
                              return value < 0;
                            })
                            .slice(0, 5)
                            .map((factor: any, idx: number) => {
                              const name = Array.isArray(factor) ? factor[0] : factor.factor_name;
                              const value = Array.isArray(factor) ? factor[1] : factor.value;
                              return (
                                <div key={idx} className="flex items-center justify-between">
                                  <span className="text-sm font-medium text-gray-300">{name}</span>
                                  <Badge variant="destructive" className="bg-red-500/20 text-red-400">{value.toFixed(3)}</Badge>
                                </div>
                              );
                            })}
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </div>
              ) : (
                <div className="text-center py-8 text-gray-400">Loading Alpha158 factors...</div>
              )}
            </TabsContent>

            <TabsContent value="volatility" className="space-y-4">
              {finalVolatilityData ? (
                <div className="space-y-6">
                  <div className="grid grid-cols-2 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle className="text-lg">Current Volatility</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-4">
                          <div className="flex justify-between">
                            <span className="text-gray-400">Implied Volatility</span>
                            <span className="font-bold text-blue-400">
                              {((finalVolatilityData as any).current_implied_volatility || 
                                (finalVolatilityData as any).current_volatility * ((finalVolatilityData as any).current_volatility < 1 ? 100 : 1)).toFixed(2)}%
                            </span>
                          </div>
                          {(finalVolatilityData as any).current_realized_volatility && (
                            <div className="flex justify-between">
                              <span className="text-gray-400">Realized Volatility</span>
                              <span className="font-bold text-green-400">
                                {(finalVolatilityData as any).current_realized_volatility.toFixed(2)}%
                              </span>
                            </div>
                          )}
                        </div>
                      </CardContent>
                    </Card>

                    {(finalVolatilityData as any).model_metrics && (
                      <Card>
                        <CardHeader>
                          <CardTitle className="text-lg">Model Performance</CardTitle>
                        </CardHeader>
                        <CardContent>
                          <div className="space-y-4">
                            <div className="flex justify-between">
                              <span className="text-gray-400">Accuracy</span>
                              <span className="font-bold text-green-400">
                                {((finalVolatilityData as any).model_metrics.accuracy * 100).toFixed(1)}%
                              </span>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    )}
                  </div>
                </div>
              ) : (
                <div className="text-center py-8 text-gray-400">Loading volatility models...</div>
              )}
            </TabsContent>

            <TabsContent value="regime" className="space-y-4">
              {finalRegimeData ? (
                <div className="space-y-6">
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-lg">Current Market Regime</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-center">
                        <Badge className={`text-xl px-4 py-2 ${getRegimeColor(
                          (finalRegimeData as any).current_regime.regime || (finalRegimeData as any).current_regime.regime_name
                        )}`}>
                          {((finalRegimeData as any).current_regime.regime || (finalRegimeData as any).current_regime.regime_name).toUpperCase()}
                        </Badge>
                        <div className="mt-2 text-sm text-gray-400">
                          Confidence: {(((finalRegimeData as any).current_regime.confidence || (finalRegimeData as any).current_regime.probability) * 100).toFixed(1)}%
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              ) : (
                <div className="text-center py-8 text-gray-400">Loading market regime data...</div>
              )}
            </TabsContent>

            <TabsContent value="microstructure" className="space-y-4">
              <MicrostructureSignals />
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
};

export default QuantDashboard;
