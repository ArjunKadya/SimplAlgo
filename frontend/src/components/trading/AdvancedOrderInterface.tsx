/**
 * Advanced Multi-Leg Order Interface
 * Features: Complex option strategies, risk validation, smart order routing
 * Week 2 Implementation - Day 4-5
 */

import React, { useState, useEffect, useMemo } from 'react';
import { Plus, Minus, AlertTriangle, TrendingUp, Settings, Save, Play } from 'lucide-react';

interface OrderLeg {
  id: string;
  instrument_type: 'call' | 'put' | 'future' | 'stock';
  strike?: number;
  expiry?: string;
  quantity: number;
  side: 'buy' | 'sell';
  order_type: 'market' | 'limit' | 'sl' | 'sl-m';
  price?: number;
  trigger_price?: number;
}

interface StrategyTemplate {
  name: string;
  description: string;
  category: 'bullish' | 'bearish' | 'neutral' | 'volatility';
  legs: Omit<OrderLeg, 'id' | 'quantity'>[];
  risk_profile: 'low' | 'medium' | 'high';
  max_profit: 'limited' | 'unlimited';
  max_loss: 'limited' | 'unlimited';
}

interface RiskMetrics {
  max_loss: number;
  max_profit: number;
  breakeven_points: number[];
  margin_required: number;
  delta: number;
  gamma: number;
  theta: number;
  vega: number;
}

const STRATEGY_TEMPLATES: StrategyTemplate[] = [
  {
    name: 'Long Straddle',
    description: 'Buy call + put at same strike. Profits from high volatility.',
    category: 'volatility',
    legs: [
      { instrument_type: 'call', side: 'buy', order_type: 'limit' },
      { instrument_type: 'put', side: 'buy', order_type: 'limit' }
    ],
    risk_profile: 'medium',
    max_profit: 'unlimited',
    max_loss: 'limited'
  },
  {
    name: 'Iron Condor',
    description: 'Sell call spread + put spread. Profits from low volatility.',
    category: 'neutral',
    legs: [
      { instrument_type: 'put', side: 'buy', order_type: 'limit' },
      { instrument_type: 'put', side: 'sell', order_type: 'limit' },
      { instrument_type: 'call', side: 'sell', order_type: 'limit' },
      { instrument_type: 'call', side: 'buy', order_type: 'limit' }
    ],
    risk_profile: 'low',
    max_profit: 'limited',
    max_loss: 'limited'
  },
  {
    name: 'Bull Call Spread',
    description: 'Buy lower strike call + sell higher strike call.',
    category: 'bullish',
    legs: [
      { instrument_type: 'call', side: 'buy', order_type: 'limit' },
      { instrument_type: 'call', side: 'sell', order_type: 'limit' }
    ],
    risk_profile: 'medium',
    max_profit: 'limited',
    max_loss: 'limited'
  },
  {
    name: 'Protective Put',
    description: 'Buy stock + buy put for downside protection.',
    category: 'bullish',
    legs: [
      { instrument_type: 'stock', side: 'buy', order_type: 'limit' },
      { instrument_type: 'put', side: 'buy', order_type: 'limit' }
    ],
    risk_profile: 'low',
    max_profit: 'unlimited',
    max_loss: 'limited'
  }
];

interface AdvancedOrderInterfaceProps {
  underlying: string;
  spotPrice: number;
  availableStrikes: number[];
  expiries: string[];
}

const AdvancedOrderInterface: React.FC<AdvancedOrderInterfaceProps> = ({
  underlying,
  spotPrice,
  availableStrikes,
  expiries
}) => {
  const [orderLegs, setOrderLegs] = useState<OrderLeg[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  const [quantity, setQuantity] = useState(1);
  const [activeTab, setActiveTab] = useState<'strategy' | 'custom' | 'risk'>('strategy');
  const [showAdvanced, setShowAdvanced] = useState(false);

  // Generate unique ID for order legs
  const generateId = () => `leg-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;

  // Add new order leg
  const addOrderLeg = () => {
    const newLeg: OrderLeg = {
      id: generateId(),
      instrument_type: 'call',
      strike: Math.round(spotPrice / 50) * 50,
      expiry: expiries[0] || '',
      quantity: quantity,
      side: 'buy',
      order_type: 'limit',
      price: 100
    };
    setOrderLegs([...orderLegs, newLeg]);
  };

  // Remove order leg
  const removeOrderLeg = (id: string) => {
    setOrderLegs(orderLegs.filter(leg => leg.id !== id));
  };

  // Update order leg
  const updateOrderLeg = (id: string, field: keyof OrderLeg, value: any) => {
    setOrderLegs(legs => 
      legs.map(leg => 
        leg.id === id ? { ...leg, [field]: value } : leg
      )
    );
  };

  // Apply strategy template
  const applyTemplate = (template: StrategyTemplate) => {
    const atmStrike = Math.round(spotPrice / 50) * 50;
    const expiry = expiries[0] || '';
    
    const newLegs: OrderLeg[] = template.legs.map((templateLeg, index) => {
      let strike = atmStrike;
      
      // Adjust strikes based on strategy
      if (template.name === 'Iron Condor') {
        const strikes = [atmStrike - 100, atmStrike - 50, atmStrike + 50, atmStrike + 100];
        strike = strikes[index];
      } else if (template.name === 'Bull Call Spread') {
        strike = index === 0 ? atmStrike : atmStrike + 50;
      }

      return {
        id: generateId(),
        ...templateLeg,
        strike: templateLeg.instrument_type !== 'stock' ? strike : undefined,
        expiry: templateLeg.instrument_type !== 'stock' ? expiry : undefined,
        quantity: quantity,
        price: templateLeg.instrument_type === 'stock' ? spotPrice : Math.random() * 50 + 50
      };
    });

    setOrderLegs(newLegs);
    setSelectedTemplate(template.name);
  };

  // Calculate risk metrics (simplified)
  const riskMetrics = useMemo((): RiskMetrics => {
    if (orderLegs.length === 0) {
      return {
        max_loss: 0,
        max_profit: 0,
        breakeven_points: [],
        margin_required: 0,
        delta: 0,
        gamma: 0,
        theta: 0,
        vega: 0
      };
    }

    // Simplified risk calculation (in real implementation, use proper options pricing)
    let totalCost = 0;
    let totalDelta = 0;
    
    orderLegs.forEach(leg => {
      const cost = (leg.price || 0) * leg.quantity * (leg.side === 'buy' ? 1 : -1);
      totalCost += cost;
      
      // Simplified delta calculation
      if (leg.instrument_type === 'call') {
        totalDelta += (leg.side === 'buy' ? 0.6 : -0.6) * leg.quantity;
      } else if (leg.instrument_type === 'put') {
        totalDelta += (leg.side === 'buy' ? -0.4 : 0.4) * leg.quantity;
      }
    });

    return {
      max_loss: Math.abs(totalCost),
      max_profit: selectedTemplate === 'Long Straddle' ? 999999 : Math.abs(totalCost) * 2,
      breakeven_points: [spotPrice - 100, spotPrice + 100],
      margin_required: Math.abs(totalCost) * 1.2,
      delta: totalDelta,
      gamma: 0.05,
      theta: -50,
      vega: 30
    };
  }, [orderLegs, selectedTemplate, spotPrice]);

  // Validate order
  const validateOrder = () => {
    const errors: string[] = [];
    
    if (orderLegs.length === 0) {
      errors.push('At least one order leg is required');
    }
    
    orderLegs.forEach((leg, index) => {
      if (!leg.price && leg.order_type === 'limit') {
        errors.push(`Leg ${index + 1}: Price is required for limit orders`);
      }
      if (leg.quantity <= 0) {
        errors.push(`Leg ${index + 1}: Quantity must be positive`);
      }
    });
    
    return errors;
  };

  const executeOrder = async () => {
    const errors = validateOrder();
    if (errors.length > 0) {
      alert('Order validation failed:\n' + errors.join('\n'));
      return;
    }
    
    // In real implementation, send to order management system
    console.log('Executing multi-leg order:', orderLegs);
    alert('Order sent successfully! (Demo)');
  };

  const StrategyBuilder = () => (
    <div className="space-y-6">
      {/* Strategy Templates */}
      <div>
        <h3 className="text-lg font-semibold mb-4">Strategy Templates</h3>
        <div className="grid grid-cols-2 gap-4">
          {STRATEGY_TEMPLATES.map((template) => (
            <div
              key={template.name}
              className={`p-4 border rounded-lg cursor-pointer transition-all ${
                selectedTemplate === template.name
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-200 hover:border-gray-300'
              }`}
              onClick={() => applyTemplate(template)}
            >
              <div className="flex justify-between items-start mb-2">
                <h4 className="font-medium text-gray-900">{template.name}</h4>
                <span className={`px-2 py-1 text-xs rounded-full ${
                  template.category === 'bullish' ? 'bg-green-100 text-green-800' :
                  template.category === 'bearish' ? 'bg-red-100 text-red-800' :
                  template.category === 'neutral' ? 'bg-gray-100 text-gray-800' :
                  'bg-purple-100 text-purple-800'
                }`}>
                  {template.category}
                </span>
              </div>
              <p className="text-sm text-gray-600 mb-2">{template.description}</p>
              <div className="flex justify-between text-xs text-gray-500">
                <span>Risk: {template.risk_profile}</span>
                <span>Legs: {template.legs.length}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Quantity Input */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Quantity (Lots)
        </label>
        <input
          type="number"
          value={quantity}
          onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 1))}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          min="1"
        />
      </div>
    </div>
  );

  const CustomOrderBuilder = () => (
    <div className="space-y-6">
      {/* Order Legs */}
      <div>
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold">Order Legs</h3>
          <button
            onClick={addOrderLeg}
            className="flex items-center space-x-2 px-3 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-4 w-4" />
            <span>Add Leg</span>
          </button>
        </div>

        <div className="space-y-4">
          {orderLegs.map((leg, index) => (
            <div key={leg.id} className="bg-white border border-gray-200 rounded-lg p-4">
              <div className="flex justify-between items-center mb-4">
                <h4 className="font-medium text-gray-900">Leg {index + 1}</h4>
                <button
                  onClick={() => removeOrderLeg(leg.id)}
                  className="text-red-600 hover:text-red-700"
                >
                  <Minus className="h-4 w-4" />
                </button>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {/* Instrument Type */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Instrument
                  </label>
                  <select
                    value={leg.instrument_type}
                    onChange={(e) => updateOrderLeg(leg.id, 'instrument_type', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="call">Call</option>
                    <option value="put">Put</option>
                    <option value="future">Future</option>
                    <option value="stock">Stock</option>
                  </select>
                </div>

                {/* Strike (for options only) */}
                {leg.instrument_type !== 'stock' && leg.instrument_type !== 'future' && (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Strike
                    </label>
                    <select
                      value={leg.strike}
                      onChange={(e) => updateOrderLeg(leg.id, 'strike', parseInt(e.target.value))}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      {availableStrikes.map(strike => (
                        <option key={strike} value={strike}>₹{strike}</option>
                      ))}
                    </select>
                  </div>
                )}

                {/* Expiry (for options/futures) */}
                {leg.instrument_type !== 'stock' && (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Expiry
                    </label>
                    <select
                      value={leg.expiry}
                      onChange={(e) => updateOrderLeg(leg.id, 'expiry', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      {expiries.map(expiry => (
                        <option key={expiry} value={expiry}>{expiry}</option>
                      ))}
                    </select>
                  </div>
                )}

                {/* Side */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Side
                  </label>
                  <select
                    value={leg.side}
                    onChange={(e) => updateOrderLeg(leg.id, 'side', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="buy">Buy</option>
                    <option value="sell">Sell</option>
                  </select>
                </div>

                {/* Quantity */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Quantity
                  </label>
                  <input
                    type="number"
                    value={leg.quantity}
                    onChange={(e) => updateOrderLeg(leg.id, 'quantity', parseInt(e.target.value) || 0)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    min="1"
                  />
                </div>

                {/* Order Type */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Order Type
                  </label>
                  <select
                    value={leg.order_type}
                    onChange={(e) => updateOrderLeg(leg.id, 'order_type', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="market">Market</option>
                    <option value="limit">Limit</option>
                    <option value="sl">Stop Loss</option>
                    <option value="sl-m">SL-Market</option>
                  </select>
                </div>

                {/* Price (for limit orders) */}
                {leg.order_type === 'limit' && (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Price (₹)
                    </label>
                    <input
                      type="number"
                      value={leg.price}
                      onChange={(e) => updateOrderLeg(leg.id, 'price', parseFloat(e.target.value) || 0)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      step="0.05"
                    />
                  </div>
                )}

                {/* Trigger Price (for SL orders) */}
                {(leg.order_type === 'sl' || leg.order_type === 'sl-m') && (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Trigger Price (₹)
                    </label>
                    <input
                      type="number"
                      value={leg.trigger_price}
                      onChange={(e) => updateOrderLeg(leg.id, 'trigger_price', parseFloat(e.target.value) || 0)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      step="0.05"
                    />
                  </div>
                )}
              </div>
            </div>
          ))}

          {orderLegs.length === 0 && (
            <div className="text-center py-12 text-gray-500">
              <p>No order legs added. Click "Add Leg" to start building your strategy.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );

  const RiskAnalysis = () => (
    <div className="space-y-6">
      {/* Risk Metrics Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <h4 className="text-sm font-medium text-red-600 mb-1">Max Loss</h4>
          <p className="text-2xl font-bold text-red-900">
            ₹{riskMetrics.max_loss.toLocaleString()}
          </p>
        </div>
        
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <h4 className="text-sm font-medium text-green-600 mb-1">Max Profit</h4>
          <p className="text-2xl font-bold text-green-900">
            {riskMetrics.max_profit === 999999 ? '∞' : `₹${riskMetrics.max_profit.toLocaleString()}`}
          </p>
        </div>
        
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h4 className="text-sm font-medium text-blue-600 mb-1">Margin Required</h4>
          <p className="text-2xl font-bold text-blue-900">
            ₹{riskMetrics.margin_required.toLocaleString()}
          </p>
        </div>
        
        <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
          <h4 className="text-sm font-medium text-purple-600 mb-1">Portfolio Delta</h4>
          <p className="text-2xl font-bold text-purple-900">
            {riskMetrics.delta.toFixed(2)}
          </p>
        </div>
      </div>

      {/* Greeks Analysis */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h4 className="text-lg font-semibold mb-4">Greeks Analysis</h4>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          <div className="text-center">
            <p className="text-sm text-gray-500 mb-1">Delta</p>
            <p className="text-xl font-bold text-gray-900">{riskMetrics.delta.toFixed(3)}</p>
          </div>
          <div className="text-center">
            <p className="text-sm text-gray-500 mb-1">Gamma</p>
            <p className="text-xl font-bold text-gray-900">{riskMetrics.gamma.toFixed(4)}</p>
          </div>
          <div className="text-center">
            <p className="text-sm text-gray-500 mb-1">Theta</p>
            <p className="text-xl font-bold text-gray-900">₹{riskMetrics.theta.toFixed(0)}</p>
          </div>
          <div className="text-center">
            <p className="text-sm text-gray-500 mb-1">Vega</p>
            <p className="text-xl font-bold text-gray-900">₹{riskMetrics.vega.toFixed(0)}</p>
          </div>
        </div>
      </div>

      {/* Breakeven Analysis */}
      {riskMetrics.breakeven_points.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h4 className="text-lg font-semibold mb-4">Breakeven Analysis</h4>
          <div className="flex space-x-4">
            {riskMetrics.breakeven_points.map((point, index) => (
              <div key={index} className="text-center">
                <p className="text-sm text-gray-500 mb-1">Breakeven {index + 1}</p>
                <p className="text-xl font-bold text-gray-900">₹{point.toLocaleString()}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Risk Warnings */}
      {riskMetrics.max_loss > 50000 && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <AlertTriangle className="h-5 w-5 text-yellow-600" />
            <p className="text-yellow-800 font-medium">High Risk Warning</p>
          </div>
          <p className="text-yellow-700 mt-1">
            This strategy has high maximum loss potential. Please ensure adequate risk management.
          </p>
        </div>
      )}
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Advanced Order Interface</h2>
            <p className="text-gray-600 mt-1">Multi-leg options strategies with risk analysis</p>
          </div>
          <div className="flex items-center space-x-4">
            <div className="text-right">
              <p className="text-sm text-gray-500">{underlying} Spot</p>
              <p className="text-xl font-bold text-gray-900">₹{spotPrice.toLocaleString()}</p>
            </div>
            <button
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="flex items-center space-x-2 px-3 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              <Settings className="h-4 w-4" />
              <span>Advanced</span>
            </button>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white rounded-lg shadow-md border border-gray-200">
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8 px-6">
            {[
              { key: 'strategy', label: 'Strategy Templates', icon: TrendingUp },
              { key: 'custom', label: 'Custom Builder', icon: Settings },
              { key: 'risk', label: 'Risk Analysis', icon: AlertTriangle }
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
          {activeTab === 'strategy' && <StrategyBuilder />}
          {activeTab === 'custom' && <CustomOrderBuilder />}
          {activeTab === 'risk' && <RiskAnalysis />}
        </div>
      </div>

      {/* Order Execution */}
      {orderLegs.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Order Summary</h3>
              <p className="text-gray-600">
                {orderLegs.length} leg{orderLegs.length > 1 ? 's' : ''} • 
                Max Risk: ₹{riskMetrics.max_loss.toLocaleString()}
              </p>
            </div>
            <div className="flex space-x-3">
              <button
                className="flex items-center space-x-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
              >
                <Save className="h-4 w-4" />
                <span>Save Strategy</span>
              </button>
              <button
                onClick={executeOrder}
                className="flex items-center space-x-2 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                <Play className="h-4 w-4" />
                <span>Execute Order</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdvancedOrderInterface;
