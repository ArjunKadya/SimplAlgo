/**
 * Live Portfolio Dashboard - Real-time P&L tracking with position management
 */

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { Button } from '../ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../ui/tabs';
import {
  Position,
  Holding
} from '../../services/api/types';
import { tradingApi } from '../../services/api/trading';
import { 
  TrendingUp, 
  TrendingDown, 
  DollarSign, 
  PieChart, 
  BarChart3,
  RefreshCw,
  Target,
  Shield
} from 'lucide-react';

interface PortfolioSummary {
  totalValue: number;
  totalPnL: number;
  totalPnLPercent: number;
  dayPnL: number;
  dayPnLPercent: number;
  investedAmount: number;
  availableMargin: number;
  usedMargin: number;
}

export const LivePortfolioDashboard: React.FC = () => {
  const [refreshInterval] = useState(5000);
  const [portfolioSummary, setPortfolioSummary] = useState<PortfolioSummary>({
    totalValue: 0,
    totalPnL: 0,
    totalPnLPercent: 0,
    dayPnL: 0,
    dayPnLPercent: 0,
    investedAmount: 0,
    availableMargin: 0,
    usedMargin: 0,
  });

  // Portfolio data state
  const [positionsData, setPositionsData] = useState<any>(null);
  const [holdingsData, setHoldingsData] = useState<any>(null);
  const [marginsData, setMarginsData] = useState<any>(null);
  const [tradesData, setTradesData] = useState<any>(null);
  const [positionsLoading, setPositionsLoading] = useState(false);
  const [holdingsLoading, setHoldingsLoading] = useState(false);

  // Fetch portfolio data function
  const fetchPortfolioData = async () => {
    setPositionsLoading(true);
    setHoldingsLoading(true);
    try {
      const [positions, holdings, margins] = await Promise.all([
        tradingApi.getPositions(),
        tradingApi.getHoldings(),
        tradingApi.getMargins()
      ]);
      
      setPositionsData({ data: positions });
      setHoldingsData(holdings);
      setMarginsData(margins);
      // TODO: Add trades API when available
      setTradesData([]);
    } catch (error) {
      console.error('Error fetching portfolio data:', error);
    } finally {
      setPositionsLoading(false);
      setHoldingsLoading(false);
    }
  };

  // Refresh functions
  const refetchPositions = () => fetchPortfolioData();
  const refetchHoldings = () => fetchPortfolioData();

  // Auto-refresh data based on refresh interval
  useEffect(() => {
    fetchPortfolioData();
    if (refreshInterval > 0) {
      const interval = setInterval(fetchPortfolioData, refreshInterval);
      return () => clearInterval(interval);
    }
  }, [refreshInterval]);

  // Suppress unused variable warning - tradesData available for future use
  void tradesData;

  // Calculate portfolio summary
  // Helper function to get positions array from response
  const getPositionsArray = (data: any): Position[] => {
    if (Array.isArray(data)) return data;
    if (data?.net && Array.isArray(data.net)) return data.net;
    if (data?.day && Array.isArray(data.day)) return data.day;
    return [];
  };

  const positionsArray = getPositionsArray(positionsData?.data);

  useEffect(() => {
    if (!positionsData && !holdingsData && !marginsData) return;

    let totalValue = 0;
    let totalPnL = 0;
    let investedAmount = 0;
    let dayPnL = 0;

    // Calculate from positions with error handling
    if (positionsData?.data) {
      console.log('Positions data:', positionsData.data);
      
      // Handle different response structures - our unified API returns { net: [], day: [] }
      const positions = Array.isArray(positionsData.data) 
        ? positionsData.data 
        : positionsData.data.net || positionsData.data.day || [];
      
      if (Array.isArray(positions)) {
        positions.forEach((position: any) => {
          const marketValue = (position.quantity || 0) * (position.last_price || position.ltp || 0);
          const invested = (position.quantity || 0) * (position.average_price || position.buy_price || 0);
          const pnl = marketValue - invested;
          
          totalValue += marketValue;
          investedAmount += invested;
          totalPnL += pnl;
          dayPnL += position.pnl || 0;
        });
      }
    }

    // Calculate from holdings with error handling
    if (holdingsData?.data) {
      console.log('Holdings data:', holdingsData.data);
      
      const holdings = Array.isArray(holdingsData.data) ? holdingsData.data : [];
      
      holdings.forEach((holding: any) => {
        const marketValue = (holding.quantity || 0) * (holding.last_price || holding.ltp || 0);
        const invested = (holding.quantity || 0) * (holding.average_price || holding.buy_price || 0);
        const pnl = marketValue - invested;
        
        totalValue += marketValue;
        investedAmount += invested;
        totalPnL += pnl;
      });
    }

    const totalPnLPercent = investedAmount ? (totalPnL / investedAmount) * 100 : 0;
    const dayPnLPercent = investedAmount ? (dayPnL / investedAmount) * 100 : 0;

    // Handle margins data with error handling
    console.log('Margins data:', marginsData);
    
    const availableMargin = marginsData?.data?.equity?.available?.cash || 
                           marginsData?.data?.available?.cash ||
                           (typeof marginsData?.data?.equity?.available === 'number' ? marginsData.data.equity.available : 0) ||
                           0;
                           
    const usedMargin = marginsData?.data?.equity?.utilised?.debits || 
                      marginsData?.data?.used?.debits ||
                      (typeof marginsData?.data?.equity?.utilised === 'number' ? marginsData.data.equity.utilised : 0) ||
                      0;

    setPortfolioSummary({
      totalValue,
      totalPnL,
      totalPnLPercent,
      dayPnL,
      dayPnLPercent,
      investedAmount,
      availableMargin,
      usedMargin,
    });
  }, [positionsData, holdingsData, marginsData]);

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 2,
    }).format(amount);
  };

  const formatPercent = (percent: number) => {
    return `${percent >= 0 ? '+' : ''}${percent.toFixed(2)}%`;
  };

  const getPnLColor = (pnl: number) => {
    return pnl >= 0 ? 'text-green-600' : 'text-red-600';
  };

  const getPnLBadgeVariant = (pnl: number) => {
    return pnl >= 0 ? 'default' : 'destructive';
  };

  const handleRefresh = () => {
    refetchPositions();
    refetchHoldings();
  };

  const PositionCard: React.FC<{ position: Position }> = ({ position }) => {
    const pnl = position.pnl || (position.last_price - position.average_price) * position.quantity;
    const pnlPercent = ((position.last_price - position.average_price) / position.average_price) * 100;
    
    return (
      <Card className="border-l-4 border-l-blue-500">
        <CardContent className="p-4">
          <div className="flex justify-between items-start mb-2">
            <div>
              <h3 className="font-semibold">{position.tradingsymbol}</h3>
              <div className="text-sm text-gray-500">
                {position.exchange} • {position.product} • Qty: {position.quantity}
              </div>
            </div>
            <Badge variant={getPnLBadgeVariant(pnl)}>
              {formatPercent(pnlPercent)}
            </Badge>
          </div>
          
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <div className="text-gray-500">Avg Price</div>
              <div className="font-medium">{formatCurrency(position.average_price)}</div>
            </div>
            <div>
              <div className="text-gray-500">LTP</div>
              <div className="font-medium">{formatCurrency(position.last_price)}</div>
            </div>
            <div>
              <div className="text-gray-500">P&L</div>
              <div className={`font-medium ${getPnLColor(pnl)}`}>
                {formatCurrency(pnl)}
              </div>
            </div>
            <div>
              <div className="text-gray-500">Value</div>
              <div className="font-medium">
                {formatCurrency(position.last_price * position.quantity)}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    );
  };

  const HoldingCard: React.FC<{ holding: Holding }> = ({ holding }) => {
    const pnl = holding.pnl || (holding.last_price - holding.average_price) * holding.quantity;
    const pnlPercent = holding.day_change_percentage || ((holding.last_price - holding.average_price) / holding.average_price) * 100;
    
    return (
      <Card className="border-l-4 border-l-green-500">
        <CardContent className="p-4">
          <div className="flex justify-between items-start mb-2">
            <div>
              <h3 className="font-semibold">{holding.tradingsymbol}</h3>
              <div className="text-sm text-gray-500">
                {holding.exchange} • Qty: {holding.quantity}
              </div>
            </div>
            <Badge variant={getPnLBadgeVariant(pnl)}>
              {formatPercent(pnlPercent)}
            </Badge>
          </div>
          
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <div className="text-gray-500">Avg Price</div>
              <div className="font-medium">{formatCurrency(holding.average_price)}</div>
            </div>
            <div>
              <div className="text-gray-500">LTP</div>
              <div className="font-medium">{formatCurrency(holding.last_price)}</div>
            </div>
            <div>
              <div className="text-gray-500">P&L</div>
              <div className={`font-medium ${getPnLColor(pnl)}`}>
                {formatCurrency(pnl)}
              </div>
            </div>
            <div>
              <div className="text-gray-500">Value</div>
              <div className="font-medium">
                {formatCurrency(holding.last_price * holding.quantity)}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    );
  };

  return (
    <div className="space-y-6">
      {/* Portfolio Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">Total Value</p>
                <p className="text-2xl font-bold">{formatCurrency(portfolioSummary.totalValue)}</p>
              </div>
              <PieChart className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">Total P&L</p>
                <p className={`text-2xl font-bold ${getPnLColor(portfolioSummary.totalPnL)}`}>
                  {formatCurrency(portfolioSummary.totalPnL)}
                </p>
                <p className={`text-sm ${getPnLColor(portfolioSummary.totalPnL)}`}>
                  {formatPercent(portfolioSummary.totalPnLPercent)}
                </p>
              </div>
              {portfolioSummary.totalPnL >= 0 ? (
                <TrendingUp className="h-8 w-8 text-green-500" />
              ) : (
                <TrendingDown className="h-8 w-8 text-red-500" />
              )}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">Day P&L</p>
                <p className={`text-2xl font-bold ${getPnLColor(portfolioSummary.dayPnL)}`}>
                  {formatCurrency(portfolioSummary.dayPnL)}
                </p>
                <p className={`text-sm ${getPnLColor(portfolioSummary.dayPnL)}`}>
                  {formatPercent(portfolioSummary.dayPnLPercent)}
                </p>
              </div>
              <BarChart3 className="h-8 w-8 text-orange-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">Available Margin</p>
                <p className="text-2xl font-bold">{formatCurrency(portfolioSummary.availableMargin)}</p>
                <p className="text-sm text-gray-500">
                  Used: {formatCurrency(portfolioSummary.usedMargin)}
                </p>
              </div>
              <DollarSign className="h-8 w-8 text-purple-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Main Portfolio Content */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <Target className="h-5 w-5" />
              Portfolio Holdings & Positions
            </CardTitle>
            <div className="flex items-center gap-2">
              <Badge variant="outline">
                Auto-refresh: {refreshInterval / 1000}s
              </Badge>
              <Button 
                variant="outline" 
                size="sm" 
                onClick={handleRefresh}
                disabled={positionsLoading || holdingsLoading}
              >
                <RefreshCw className={`h-4 w-4 ${positionsLoading || holdingsLoading ? 'animate-spin' : ''}`} />
                Refresh
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="positions" className="w-full">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="positions">
                Positions ({positionsArray.length || 0})
              </TabsTrigger>
              <TabsTrigger value="holdings">
                Holdings ({holdingsData?.data?.length || 0})
              </TabsTrigger>
              <TabsTrigger value="analytics">
                Analytics
              </TabsTrigger>
            </TabsList>

            <TabsContent value="positions" className="space-y-4">
              {positionsLoading ? (
                <div className="text-center py-8">Loading positions...</div>
              ) : (positionsArray && positionsArray.length > 0) ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {positionsArray.map((position: Position, index: number) => (
                    <PositionCard key={index} position={position} />
                  ))}
                </div>
              ) : (
                <div className="text-center py-8 text-gray-500">
                  No open positions
                </div>
              )}
            </TabsContent>

            <TabsContent value="holdings" className="space-y-4">
              {holdingsLoading ? (
                <div className="text-center py-8">Loading holdings...</div>
              ) : (holdingsData?.data && holdingsData.data.length > 0) ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {holdingsData.data.map((holding: Holding, index: number) => (
                    <HoldingCard key={holding.instrument_token || index} holding={holding} />
                  ))}
                </div>
              ) : (
                <div className="text-center py-8 text-gray-500">
                  No holdings available
                </div>
              )}
            </TabsContent>

            <TabsContent value="analytics" className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Risk Metrics */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-lg flex items-center gap-2">
                      <Shield className="h-5 w-5" />
                      Risk Metrics
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Portfolio Beta</span>
                        <span className="font-medium">1.23</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Volatility (30D)</span>
                        <span className="font-medium">18.5%</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Sharpe Ratio</span>
                        <span className="font-medium">1.45</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Max Drawdown</span>
                        <span className="font-medium text-red-600">-8.2%</span>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Sector Allocation */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-lg">Sector Allocation</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="flex justify-between items-center">
                        <span className="text-gray-600">Financial Services</span>
                        <div className="flex items-center gap-2">
                          <div className="w-20 h-2 bg-gray-200 rounded">
                            <div className="w-3/5 h-full bg-blue-500 rounded"></div>
                          </div>
                          <span className="text-sm font-medium">60%</span>
                        </div>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-gray-600">Technology</span>
                        <div className="flex items-center gap-2">
                          <div className="w-20 h-2 bg-gray-200 rounded">
                            <div className="w-1/4 h-full bg-green-500 rounded"></div>
                          </div>
                          <span className="text-sm font-medium">25%</span>
                        </div>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-gray-600">Others</span>
                        <div className="flex items-center gap-2">
                          <div className="w-20 h-2 bg-gray-200 rounded">
                            <div className="w-1/6 h-full bg-purple-500 rounded"></div>
                          </div>
                          <span className="text-sm font-medium">15%</span>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
};
