/**
 * Risk Control Center - Advanced Risk Management Dashboard
 * Portfolio VaR, Stress Testing, Correlation Analysis, Dynamic Hedging
 */

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { Button } from '../ui/button';
import { Label } from '../ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../ui/tabs';
import { Progress } from '../ui/progress';
import { Alert, AlertDescription } from '../ui/alert';
import { tradingApi } from '../../services/api/trading';
import { Position, Holding, Margin } from '../../services/api/types';
import { 
  Shield,
  AlertTriangle,
  TrendingDown,
  BarChart3,
  PieChart,
  Target,
  Zap,
  RefreshCw
} from 'lucide-react';

interface VaRCalculation {
  timeframe: '1D' | '1W' | '1M';
  confidence: 95 | 99;
  method: 'historical' | 'parametric' | 'monte_carlo';
  value: number;
  percentage: number;
}

interface StressTest {
  scenario: string;
  description: string;
  impact: number;
  probability: number;
  mitigation: string;
}

interface CorrelationMatrix {
  symbols: string[];
  correlations: number[][];
}

interface HedgeRecommendation {
  instrument: string;
  action: 'BUY' | 'SELL';
  quantity: number;
  reasoning: string;
  effectiveness: number;
}

interface RiskMetrics {
  portfolioValue: number;
  var: VaRCalculation[];
  maxDrawdown: number;
  sharpeRatio: number;
  beta: number;
  concentrationRisk: number;
  leverage: number;
}

export const RiskControlCenter: React.FC = () => {
  const [selectedTimeframe, setSelectedTimeframe] = useState<'1D' | '1W' | '1M'>('1D');
  const [confidence, setConfidence] = useState<95 | 99>(95);
  const [varMethod, setVarMethod] = useState<'historical' | 'parametric' | 'monte_carlo'>('historical');
  const [loading, setLoading] = useState(false);

  // Portfolio data state
  const [positions, setPositions] = useState<Position[]>([]);
  const [holdings, setHoldings] = useState<Holding[]>([]);
  const [margins, setMargins] = useState<Margin | null>(null);

  // Fetch portfolio data function
  const fetchPortfolioData = async () => {
    setLoading(true);
    try {
      const [positionsData, holdingsData, marginsData] = await Promise.all([
        tradingApi.getPositions(),
        tradingApi.getHoldings(),
        tradingApi.getMargins()
      ]);
      
      setPositions(positionsData.net || []);
      setHoldings(holdingsData);
      setMargins(marginsData);
    } catch (error) {
      console.error('Error fetching portfolio data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Refresh functions
  const refetchPositions = () => fetchPortfolioData();
  const refetchHoldings = () => fetchPortfolioData();
  const refetchMargins = () => fetchPortfolioData();

  // Auto-refresh data every 30 seconds
  useEffect(() => {
    fetchPortfolioData();
    const interval = setInterval(fetchPortfolioData, 30000);
    return () => clearInterval(interval);
  }, []);

  // Mock risk metrics (in production, these would come from backend calculations)
  const [riskMetrics, setRiskMetrics] = useState<RiskMetrics>({
    portfolioValue: 1250000,
    var: [
      { timeframe: '1D', confidence: 95, method: 'historical', value: 25000, percentage: 2.0 },
      { timeframe: '1W', confidence: 95, method: 'historical', value: 62500, percentage: 5.0 },
      { timeframe: '1M', confidence: 95, method: 'historical', value: 125000, percentage: 10.0 }
    ],
    maxDrawdown: 8.5,
    sharpeRatio: 1.85,
    beta: 1.25,
    concentrationRisk: 15.2,
    leverage: 2.1
  });

  const [stressTests] = useState<StressTest[]>([
    {
      scenario: 'Market Crash (-20%)',
      description: 'Broad market decline of 20% over 5 days',
      impact: -180000,
      probability: 5,
      mitigation: 'Increase hedge ratio, reduce leverage'
    },
    {
      scenario: 'Volatility Spike (+50%)',
      description: 'VIX increases from 18 to 27',
      impact: -45000,
      probability: 15,
      mitigation: 'Long volatility positions, reduce delta exposure'
    },
    {
      scenario: 'Interest Rate Shock (+200bp)',
      description: 'RBI raises rates by 200 basis points',
      impact: -32000,
      probability: 8,
      mitigation: 'Duration hedging, shift to floating rate'
    },
    {
      scenario: 'Currency Devaluation (-10%)',
      description: 'INR weakens by 10% against USD',
      impact: 25000,
      probability: 12,
      mitigation: 'USD hedging, export-focused stocks'
    }
  ]);

  const [correlationMatrix] = useState<CorrelationMatrix>({
    symbols: ['NIFTY', 'BANKNIFTY', 'RELIANCE', 'TCS', 'INFY'],
    correlations: [
      [1.00, 0.85, 0.78, 0.65, 0.62],
      [0.85, 1.00, 0.72, 0.58, 0.55],
      [0.78, 0.72, 1.00, 0.45, 0.42],
      [0.65, 0.58, 0.45, 1.00, 0.78],
      [0.62, 0.55, 0.42, 0.78, 1.00]
    ]
  });

  const [hedgeRecommendations] = useState<HedgeRecommendation[]>([
    {
      instrument: 'NIFTY 24800 PUT',
      action: 'BUY',
      quantity: 50,
      reasoning: 'Portfolio delta too high, need downside protection',
      effectiveness: 85
    },
    {
      instrument: 'VIX CALL 20',
      action: 'BUY',
      quantity: 25,
      reasoning: 'Low volatility exposure, hedge against vol spike',
      effectiveness: 72
    },
    {
      instrument: 'USDINR FUTURE',
      action: 'SELL',
      quantity: 10,
      reasoning: 'High USD exposure, hedge currency risk',
      effectiveness: 68
    }
  ]);

  // Calculate real-time risk metrics
  const calculateRiskMetrics = async () => {
    setLoading(true);
    try {
      // In production, this would call backend risk calculation API
      await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate API call
      
      // Update risk metrics with fresh calculations
      setRiskMetrics(prev => ({
        ...prev,
        var: prev.var.map(v => ({
          ...v,
          value: v.value * (0.95 + Math.random() * 0.1), // Simulate fluctuation
          percentage: v.percentage * (0.95 + Math.random() * 0.1)
        }))
      }));
    } catch (error) {
      console.error('Error calculating risk metrics:', error);
    } finally {
      setLoading(false);
    }
  };

  const refreshAllData = () => {
    refetchPositions();
    refetchHoldings();
    refetchMargins();
    calculateRiskMetrics();
  };

  const getVaRByTimeframe = (timeframe: string) => {
    return riskMetrics.var.find(v => v.timeframe === timeframe);
  };

  const getRiskLevel = (percentage: number) => {
    if (percentage <= 2) return { level: 'Low', color: 'text-green-600 bg-green-100' };
    if (percentage <= 5) return { level: 'Medium', color: 'text-yellow-600 bg-yellow-100' };
    return { level: 'High', color: 'text-red-600 bg-red-100' };
  };

  const getCorrelationColor = (correlation: number) => {
    const abs = Math.abs(correlation);
    if (abs >= 0.8) return 'bg-red-100 text-red-800';
    if (abs >= 0.6) return 'bg-yellow-100 text-yellow-800';
    if (abs >= 0.4) return 'bg-blue-100 text-blue-800';
    return 'bg-gray-100 text-gray-800';
  };

  useEffect(() => {
    calculateRiskMetrics();
  }, [selectedTimeframe, confidence, varMethod]);

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Risk Control Center</h1>
          <p className="text-gray-600">Portfolio risk management and analysis</p>
        </div>
        <Button onClick={refreshAllData} disabled={loading}>
          <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
          Refresh All
        </Button>
      </div>

      {/* Risk Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Portfolio VaR (1D)</p>
                <p className="text-2xl font-bold">₹{getVaRByTimeframe('1D')?.value.toLocaleString()}</p>
                <p className="text-sm text-gray-500">{getVaRByTimeframe('1D')?.percentage.toFixed(1)}% of portfolio</p>
              </div>
              <Shield className="h-8 w-8 text-blue-600" />
            </div>
            <Badge className={getRiskLevel(getVaRByTimeframe('1D')?.percentage || 0).color}>
              {getRiskLevel(getVaRByTimeframe('1D')?.percentage || 0).level} Risk
            </Badge>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Max Drawdown</p>
                <p className="text-2xl font-bold text-red-600">{riskMetrics.maxDrawdown}%</p>
                <p className="text-sm text-gray-500">Historical worst case</p>
              </div>
              <TrendingDown className="h-8 w-8 text-red-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Sharpe Ratio</p>
                <p className="text-2xl font-bold text-green-600">{riskMetrics.sharpeRatio}</p>
                <p className="text-sm text-gray-500">Risk-adjusted return</p>
              </div>
              <Target className="h-8 w-8 text-green-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Portfolio Beta</p>
                <p className="text-2xl font-bold">{riskMetrics.beta}</p>
                <p className="text-sm text-gray-500">Market sensitivity</p>
              </div>
              <BarChart3 className="h-8 w-8 text-purple-600" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Main Risk Analysis Tabs */}
      <Tabs defaultValue="var" className="space-y-4">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="var">Value at Risk</TabsTrigger>
          <TabsTrigger value="stress">Stress Testing</TabsTrigger>
          <TabsTrigger value="correlation">Correlation</TabsTrigger>
          <TabsTrigger value="hedging">Hedging</TabsTrigger>
        </TabsList>

        {/* VaR Analysis */}
        <TabsContent value="var" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Shield className="h-5 w-5" />
                Value at Risk Analysis
              </CardTitle>
              <div className="flex gap-4">
                <div>
                  <Label>Timeframe</Label>
                  <Select value={selectedTimeframe} onValueChange={(value: any) => setSelectedTimeframe(value)}>
                    <SelectTrigger className="w-32">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="1D">1 Day</SelectItem>
                      <SelectItem value="1W">1 Week</SelectItem>
                      <SelectItem value="1M">1 Month</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label>Confidence</Label>
                  <Select value={confidence.toString()} onValueChange={(value: any) => setConfidence(parseInt(value) as 95 | 99)}>
                    <SelectTrigger className="w-24">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="95">95%</SelectItem>
                      <SelectItem value="99">99%</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label>Method</Label>
                  <Select value={varMethod} onValueChange={(value: any) => setVarMethod(value)}>
                    <SelectTrigger className="w-36">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="historical">Historical</SelectItem>
                      <SelectItem value="parametric">Parametric</SelectItem>
                      <SelectItem value="monte_carlo">Monte Carlo</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {riskMetrics.var.map((var_calc, index) => (
                  <div key={index} className="border rounded-lg p-4">
                    <h4 className="font-semibold mb-2">{var_calc.timeframe} VaR</h4>
                    <div className="text-2xl font-bold mb-1">₹{var_calc.value.toLocaleString()}</div>
                    <div className="text-sm text-gray-600 mb-2">{var_calc.percentage.toFixed(2)}% of portfolio</div>
                    <Progress value={var_calc.percentage} className="h-2" />
                    <div className="mt-2">
                      <Badge className={getRiskLevel(var_calc.percentage).color}>
                        {confidence}% Confidence
                      </Badge>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Stress Testing */}
        <TabsContent value="stress" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <AlertTriangle className="h-5 w-5" />
                Stress Test Scenarios
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {stressTests.map((test, index) => (
                  <div key={index} className="border rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <h4 className="font-semibold">{test.scenario}</h4>
                      <Badge variant={test.impact < 0 ? "destructive" : "default"}>
                        {test.impact > 0 ? '+' : ''}₹{test.impact.toLocaleString()}
                      </Badge>
                    </div>
                    <p className="text-sm text-gray-600 mb-2">{test.description}</p>
                    <div className="flex justify-between items-center mb-2">
                      <span className="text-sm">Probability: {test.probability}%</span>
                      <Progress value={test.probability} className="w-24 h-2" />
                    </div>
                    <div className="bg-blue-50 rounded p-2 text-sm">
                      <strong>Mitigation:</strong> {test.mitigation}
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Correlation Analysis */}
        <TabsContent value="correlation" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <PieChart className="h-5 w-5" />
                Correlation Matrix
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr>
                      <th className="text-left p-2"></th>
                      {correlationMatrix.symbols.map(symbol => (
                        <th key={symbol} className="text-center p-2 font-semibold">{symbol}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {correlationMatrix.symbols.map((symbol, i) => (
                      <tr key={symbol}>
                        <td className="font-semibold p-2">{symbol}</td>
                        {correlationMatrix.correlations[i].map((corr, j) => (
                          <td key={j} className="text-center p-1">
                            <span className={`inline-block px-2 py-1 rounded text-xs font-medium ${getCorrelationColor(corr)}`}>
                              {corr.toFixed(2)}
                            </span>
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="mt-4 text-sm text-gray-600">
                <p><strong>Interpretation:</strong> High correlations (&gt;0.8) indicate concentration risk. 
                Consider diversification when correlations exceed 0.7.</p>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Dynamic Hedging */}
        <TabsContent value="hedging" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Zap className="h-5 w-5" />
                Dynamic Hedge Recommendations
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {hedgeRecommendations.map((hedge, index) => (
                  <div key={index} className="border rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <h4 className="font-semibold">{hedge.instrument}</h4>
                      <div className="flex gap-2">
                        <Badge variant={hedge.action === 'BUY' ? "default" : "destructive"}>
                          {hedge.action} {hedge.quantity}
                        </Badge>
                        <Badge variant="outline">
                          {hedge.effectiveness}% Effective
                        </Badge>
                      </div>
                    </div>
                    <p className="text-sm text-gray-600 mb-3">{hedge.reasoning}</p>
                    <div className="flex justify-between items-center">
                      <Progress value={hedge.effectiveness} className="flex-1 mr-4" />
                      <Button size="sm">
                        Execute Hedge
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Risk Alerts */}
      {riskMetrics.var[0].percentage > 3 && (
        <Alert>
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            <strong>Risk Alert:</strong> Portfolio VaR exceeds 3% threshold. 
            Consider reducing position sizes or implementing hedges.
          </AlertDescription>
        </Alert>
      )}
    </div>
  );
};

export default RiskControlCenter;
