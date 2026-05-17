/**
 * Advanced Options Analytics Component
 * Features: Greeks visualization, IV surface, advanced analytics
 * Week 2 Implementation - Day 1-3
 */

import React, { useState, useEffect, useMemo } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ScatterChart, Scatter, Surface } from 'recharts';
import { TrendingUp, TrendingDown, Activity, Calculator, Eye, BarChart3 } from 'lucide-react';

interface OptionContract {
  strike: number;
  call_ltp: number;
  put_ltp: number;
  call_oi: number;
  put_oi: number;
  call_volume: number;
  put_volume: number;
  call_iv: number;
  put_iv: number;
  time_to_expiry: number; // in years
}

interface Greeks {
  delta: number;
  gamma: number;
  theta: number;
  vega: number;
  rho: number;
}

interface OptionAnalyticsProps {
  underlying: string;
  spotPrice: number;
  riskFreeRate?: number;
}

const AdvancedOptionsAnalytics: React.FC<OptionAnalyticsProps> = ({ 
  underlying, 
  spotPrice, 
  riskFreeRate = 0.06 
}) => {
  const [contracts, setContracts] = useState<OptionContract[]>([]);
  const [selectedStrike, setSelectedStrike] = useState<number | null>(null);
  const [activeTab, setActiveTab] = useState<'greeks' | 'iv-surface' | 'payoff' | 'flow'>('greeks');
  const [loading, setLoading] = useState(false);

  // Black-Scholes Greeks calculation
  const calculateGreeks = (
    S: number, K: number, T: number, r: number, sigma: number, optionType: 'call' | 'put'
  ): Greeks => {
    const d1 = (Math.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * Math.sqrt(T));
    const d2 = d1 - sigma * Math.sqrt(T);
    
    const N = (x: number) => 0.5 * (1 + erf(x / Math.sqrt(2)));
    const n = (x: number) => Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI);
    
    // Error function approximation
    function erf(x: number): number {
      const a1 = 0.254829592;
      const a2 = -0.284496736;
      const a3 = 1.421413741;
      const a4 = -1.453152027;
      const a5 = 1.061405429;
      const p = 0.3275911;
      
      const sign = x >= 0 ? 1 : -1;
      x = Math.abs(x);
      
      const t = 1.0 / (1.0 + p * x);
      const y = 1.0 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * Math.exp(-x * x);
      
      return sign * y;
    }

    let delta: number, gamma: number, theta: number, vega: number, rho: number;

    if (optionType === 'call') {
      delta = N(d1);
      theta = -(S * n(d1) * sigma) / (2 * Math.sqrt(T)) - r * K * Math.exp(-r * T) * N(d2);
      rho = K * T * Math.exp(-r * T) * N(d2);
    } else {
      delta = -N(-d1);
      theta = -(S * n(d1) * sigma) / (2 * Math.sqrt(T)) + r * K * Math.exp(-r * T) * N(-d2);
      rho = -K * T * Math.exp(-r * T) * N(-d2);
    }

    gamma = n(d1) / (S * sigma * Math.sqrt(T));
    vega = S * n(d1) * Math.sqrt(T) / 100; // Per 1% change in volatility
    
    return { delta, gamma, theta: theta / 365, vega, rho: rho / 100 };
  };

  // Generate mock option data with Greeks
  const generateMockOptionsData = (): OptionContract[] => {
    const strikes = Array.from({ length: 15 }, (_, i) => {
      const baseStrike = Math.floor(spotPrice / 50) * 50;
      return baseStrike + (i - 7) * 50;
    });

    return strikes.map(strike => {
      const timeToExpiry = 0.08; // ~1 month
      const callIV = 0.15 + Math.random() * 0.15; // 15-30% IV
      const putIV = callIV + (Math.random() - 0.5) * 0.02; // Put-call IV skew
      
      return {
        strike,
        call_ltp: Math.max(spotPrice - strike, 0) + Math.random() * 20,
        put_ltp: Math.max(strike - spotPrice, 0) + Math.random() * 20,
        call_oi: Math.floor(Math.random() * 50000) + 10000,
        put_oi: Math.floor(Math.random() * 50000) + 10000,
        call_volume: Math.floor(Math.random() * 5000) + 100,
        put_volume: Math.floor(Math.random() * 5000) + 100,
        call_iv: callIV,
        put_iv: putIV,
        time_to_expiry: timeToExpiry
      };
    });
  };

  useEffect(() => {
    setContracts(generateMockOptionsData());
  }, [spotPrice]);

  // Calculate Greeks for all contracts
  const contractsWithGreeks = useMemo(() => {
    return contracts.map(contract => {
      const callGreeks = calculateGreeks(
        spotPrice, contract.strike, contract.time_to_expiry, 
        riskFreeRate, contract.call_iv, 'call'
      );
      const putGreeks = calculateGreeks(
        spotPrice, contract.strike, contract.time_to_expiry, 
        riskFreeRate, contract.put_iv, 'put'
      );
      
      return {
        ...contract,
        call_greeks: callGreeks,
        put_greeks: putGreeks
      };
    });
  }, [contracts, spotPrice, riskFreeRate]);

  // IV Surface data
  const ivSurfaceData = useMemo(() => {
    const maturities = [0.03, 0.08, 0.25, 0.5]; // 1 week to 6 months
    const strikes = contractsWithGreeks.map(c => c.strike);
    
    return maturities.flatMap(maturity => 
      strikes.map(strike => {
        const moneyness = strike / spotPrice;
        // SVI model approximation for IV surface
        const baseIV = 0.18;
        const skew = -0.1 * (moneyness - 1);
        const termStructure = 0.02 * Math.sqrt(maturity);
        const iv = baseIV + skew + termStructure + (Math.random() - 0.5) * 0.02;
        
        return {
          strike,
          maturity,
          iv: Math.max(0.05, iv),
          moneyness
        };
      })
    );
  }, [contractsWithGreeks, spotPrice]);

  // Portfolio Greeks calculation
  const portfolioGreeks = useMemo(() => {
    // Assuming equal position sizes for demo
    const totalDelta = contractsWithGreeks.reduce((sum, c) => sum + c.call_greeks.delta - c.put_greeks.delta, 0) / contractsWithGreeks.length;
    const totalGamma = contractsWithGreeks.reduce((sum, c) => sum + c.call_greeks.gamma + c.put_greeks.gamma, 0) / contractsWithGreeks.length;
    const totalTheta = contractsWithGreeks.reduce((sum, c) => sum + c.call_greeks.theta + c.put_greeks.theta, 0) / contractsWithGreeks.length;
    const totalVega = contractsWithGreeks.reduce((sum, c) => sum + c.call_greeks.vega + c.put_greeks.vega, 0) / contractsWithGreeks.length;
    
    return { totalDelta, totalGamma, totalTheta, totalVega };
  }, [contractsWithGreeks]);

  const refreshData = async () => {
    setLoading(true);
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1000));
    setContracts(generateMockOptionsData());
    setLoading(false);
  };

  const GreeksVisualization = () => (
    <div className="space-y-6">
      {/* Portfolio Greeks Summary */}
      <div className="grid grid-cols-4 gap-4">
        <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-lg border border-blue-200">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-blue-600">Portfolio Delta</h3>
            <TrendingUp className="h-4 w-4 text-blue-500" />
          </div>
          <p className="text-2xl font-bold text-blue-900 mt-2">
            {portfolioGreeks.totalDelta.toFixed(3)}
          </p>
        </div>
        
        <div className="bg-gradient-to-br from-green-50 to-green-100 p-4 rounded-lg border border-green-200">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-green-600">Portfolio Gamma</h3>
            <Activity className="h-4 w-4 text-green-500" />
          </div>
          <p className="text-2xl font-bold text-green-900 mt-2">
            {portfolioGreeks.totalGamma.toFixed(4)}
          </p>
        </div>
        
        <div className="bg-gradient-to-br from-red-50 to-red-100 p-4 rounded-lg border border-red-200">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-red-600">Portfolio Theta</h3>
            <TrendingDown className="h-4 w-4 text-red-500" />
          </div>
          <p className="text-2xl font-bold text-red-900 mt-2">
            ₹{portfolioGreeks.totalTheta.toFixed(2)}
          </p>
        </div>
        
        <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-4 rounded-lg border border-purple-200">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-purple-600">Portfolio Vega</h3>
            <BarChart3 className="h-4 w-4 text-purple-500" />
          </div>
          <p className="text-2xl font-bold text-purple-900 mt-2">
            ₹{portfolioGreeks.totalVega.toFixed(2)}
          </p>
        </div>
      </div>

      {/* Greeks by Strike Chart */}
      <div className="bg-white p-6 rounded-lg shadow-md border">
        <h3 className="text-lg font-semibold mb-4">Greeks by Strike Price</h3>
        <ResponsiveContainer width="100%" height={400}>
          <LineChart data={contractsWithGreeks}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis 
              dataKey="strike" 
              stroke="#666"
              tickFormatter={(value) => `₹${value}`}
            />
            <YAxis stroke="#666" />
            <Tooltip 
              formatter={(value: any, name: string) => [
                typeof value === 'number' ? value.toFixed(4) : value, 
                name
              ]}
              labelFormatter={(strike) => `Strike: ₹${strike}`}
            />
            <Line 
              type="monotone" 
              dataKey="call_greeks.delta" 
              stroke="#3b82f6" 
              strokeWidth={2}
              name="Call Delta"
              dot={{ fill: '#3b82f6', r: 3 }}
            />
            <Line 
              type="monotone" 
              dataKey="put_greeks.delta" 
              stroke="#ef4444" 
              strokeWidth={2}
              name="Put Delta"
              dot={{ fill: '#ef4444', r: 3 }}
            />
            <Line 
              type="monotone" 
              dataKey="call_greeks.gamma" 
              stroke="#10b981" 
              strokeWidth={2}
              name="Gamma"
              dot={{ fill: '#10b981', r: 3 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );

  const IVSurfaceVisualization = () => (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-lg shadow-md border">
        <h3 className="text-lg font-semibold mb-4">Implied Volatility Surface</h3>
        <ResponsiveContainer width="100%" height={400}>
          <ScatterChart data={ivSurfaceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis 
              dataKey="moneyness" 
              stroke="#666"
              tickFormatter={(value) => value.toFixed(2)}
              label={{ value: 'Moneyness (Strike/Spot)', position: 'insideBottom', offset: -10 }}
            />
            <YAxis 
              dataKey="maturity" 
              stroke="#666"
              tickFormatter={(value) => `${(value * 12).toFixed(0)}M`}
              label={{ value: 'Time to Expiry', angle: -90, position: 'insideLeft' }}
            />
            <Tooltip 
              formatter={(value: any, name: string) => [
                name === 'iv' ? `${(value * 100).toFixed(1)}%` : value.toFixed(3), 
                name === 'iv' ? 'Implied Volatility' : name
              ]}
              labelFormatter={(_, payload) => {
                if (payload && payload[0]) {
                  const data = payload[0].payload;
                  return `Strike: ₹${data.strike} | Maturity: ${(data.maturity * 12).toFixed(0)} months`;
                }
                return '';
              }}
            />
            <Scatter 
              dataKey="iv" 
              fill="#8884d8"
              fillOpacity={0.7}
            />
          </ScatterChart>
        </ResponsiveContainer>
      </div>

      {/* IV Term Structure */}
      <div className="bg-white p-6 rounded-lg shadow-md border">
        <h3 className="text-lg font-semibold mb-4">ATM IV Term Structure</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart 
            data={ivSurfaceData
              .filter(d => Math.abs(d.moneyness - 1) < 0.02)
              .sort((a, b) => a.maturity - b.maturity)
            }
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis 
              dataKey="maturity" 
              stroke="#666"
              tickFormatter={(value) => `${(value * 12).toFixed(0)}M`}
            />
            <YAxis 
              stroke="#666"
              tickFormatter={(value) => `${(value * 100).toFixed(0)}%`}
            />
            <Tooltip 
              formatter={(value: any) => [`${(value * 100).toFixed(1)}%`, 'IV']}
              labelFormatter={(maturity) => `Maturity: ${(maturity * 12).toFixed(0)} months`}
            />
            <Line 
              type="monotone" 
              dataKey="iv" 
              stroke="#f59e0b" 
              strokeWidth={3}
              dot={{ fill: '#f59e0b', r: 4 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Advanced Options Analytics</h2>
            <p className="text-gray-600 mt-1">Greeks, IV Surface & Advanced Risk Metrics</p>
          </div>
          <div className="flex items-center space-x-4">
            <div className="text-right">
              <p className="text-sm text-gray-500">Spot Price</p>
              <p className="text-xl font-bold text-gray-900">₹{spotPrice.toLocaleString()}</p>
            </div>
            <button
              onClick={refreshData}
              disabled={loading}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
            >
              {loading ? 'Refreshing...' : '🔄 Refresh'}
            </button>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white rounded-lg shadow-md border border-gray-200">
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8 px-6">
            {[
              { key: 'greeks', label: 'Greeks Analysis', icon: Calculator },
              { key: 'iv-surface', label: 'IV Surface', icon: Eye },
              { key: 'payoff', label: 'Payoff Diagrams', icon: BarChart3 },
              { key: 'flow', label: 'Options Flow', icon: Activity }
            ].map(({ key, label, icon: Icon }) => (
              <button
                key={key}
                onClick={() => setActiveTab(key as any)}
                className={`py-4 px-2 border-b-2 font-medium text-sm flex items-center space-x-2 transition-colors ${
                  activeTab === key
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <Icon className="h-4 w-4" />
                <span>{label}</span>
              </button>
            ))}
          </nav>
        </div>

        <div className="p-6">
          {activeTab === 'greeks' && <GreeksVisualization />}
          {activeTab === 'iv-surface' && <IVSurfaceVisualization />}
          {activeTab === 'payoff' && (
            <div className="text-center py-12">
              <p className="text-gray-500">Payoff Diagrams - Coming Next!</p>
            </div>
          )}
          {activeTab === 'flow' && (
            <div className="text-center py-12">
              <p className="text-gray-500">Options Flow Analysis - Coming Next!</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AdvancedOptionsAnalytics;
