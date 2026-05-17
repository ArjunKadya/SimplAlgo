import React, { useState, useEffect } from 'react';
import { 
  TrendingUp, 
  Activity, 
  DollarSign, 
  Target, 
  Shield,
  BarChart3,
  Zap,
  ArrowUp,
  ArrowDown,
  Eye,
  RefreshCw
} from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string | number;
  change?: number;
  changeType?: 'currency' | 'percentage' | 'number';
  icon: React.ComponentType<any>;
  color: 'green' | 'red' | 'blue' | 'purple' | 'yellow' | 'gray';
  trend?: 'up' | 'down' | 'neutral';
  subtitle?: string;
  loading?: boolean;
}

const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  change,
  changeType = 'number',
  icon: Icon,
  color,
  trend,
  subtitle,
  loading = false
}) => {
  const colorClasses = {
    green: 'from-green-500 to-emerald-600',
    red: 'from-red-500 to-rose-600',
    blue: 'from-blue-500 to-cyan-600',
    purple: 'from-purple-500 to-violet-600',
    yellow: 'from-yellow-500 to-orange-600',
    gray: 'from-gray-500 to-slate-600'
  };

  const formatChange = (change: number) => {
    const prefix = change > 0 ? '+' : '';
    switch (changeType) {
      case 'currency':
        return `${prefix}₹${Math.abs(change).toLocaleString('en-IN')}`;
      case 'percentage':
        return `${prefix}${change.toFixed(2)}%`;
      default:
        return `${prefix}${change.toLocaleString('en-IN')}`;
    }
  };

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 hover:border-gray-700 transition-all duration-200 group">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-2 mb-2">
            <div className={`p-2 rounded-lg bg-gradient-to-r ${colorClasses[color]} bg-opacity-20`}>
              <Icon size={20} className={`text-${color}-400`} />
            </div>
            {loading && (
              <RefreshCw size={16} className="text-gray-400 animate-spin" />
            )}
          </div>
          
          <h3 className="text-sm font-medium text-gray-400 mb-1">{title}</h3>
          <div className="flex items-baseline space-x-2">
            <span className="text-2xl font-bold text-white">
              {typeof value === 'number' ? value.toLocaleString('en-IN') : value}
            </span>
            {change !== undefined && (
              <div className={`flex items-center space-x-1 ${
                trend === 'up' ? 'text-green-500' : 
                trend === 'down' ? 'text-red-500' : 
                'text-gray-400'
              }`}>
                {trend === 'up' && <ArrowUp size={14} />}
                {trend === 'down' && <ArrowDown size={14} />}
                <span className="text-sm font-medium">
                  {formatChange(change)}
                </span>
              </div>
            )}
          </div>
          {subtitle && (
            <p className="text-xs text-gray-500 mt-1">{subtitle}</p>
          )}
        </div>
        
        <div className="opacity-0 group-hover:opacity-100 transition-opacity">
          <button className="p-1 rounded text-gray-400 hover:text-white">
            <Eye size={16} />
          </button>
        </div>
      </div>
    </div>
  );
};

interface DashboardContainerProps {
  children?: React.ReactNode;
}

const DashboardContainer: React.FC<DashboardContainerProps> = ({ children }) => {
  const [metrics, setMetrics] = useState({
    totalPnL: 4743.75,
    todayPnL: 1247.32,
    totalPositions: 8,
    activeStrategies: 3,
    winRate: 68.5,
    sharpeRatio: 1.34,
    maxDrawdown: -8500,
    availableMargin: 75000,
    totalExposure: 125000,
    utilizationPercent: 62.5,
    var: 15000,
    portfolioValue: 245670
  });

  const [loading, setLoading] = useState(false);

  // Simulate real-time updates
  useEffect(() => {
    const interval = setInterval(() => {
      setMetrics(prev => ({
        ...prev,
        totalPnL: prev.totalPnL + (Math.random() - 0.5) * 100,
        todayPnL: prev.todayPnL + (Math.random() - 0.5) * 50,
        winRate: prev.winRate + (Math.random() - 0.5) * 0.1
      }));
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const refreshData = () => {
    setLoading(true);
    setTimeout(() => setLoading(false), 1000);
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Trading Dashboard</h1>
          <p className="text-gray-400 mt-1">Real-time portfolio performance and analytics</p>
        </div>
        <button
          onClick={refreshData}
          className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors"
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          <span>Refresh</span>
        </button>
      </div>

      {/* Key Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard
          title="Total P&L"
          value={`₹${metrics.totalPnL.toLocaleString('en-IN')}`}
          change={1247.32}
          changeType="currency"
          icon={DollarSign}
          color="green"
          trend="up"
          subtitle="All-time performance"
          loading={loading}
        />
        
        <MetricCard
          title="Today's P&L"
          value={`₹${metrics.todayPnL.toLocaleString('en-IN')}`}
          change={8.5}
          changeType="percentage"
          icon={TrendingUp}
          color="blue"
          trend="up"
          subtitle="Since market open"
          loading={loading}
        />
        
        <MetricCard
          title="Active Positions"
          value={metrics.totalPositions}
          change={2}
          icon={Target}
          color="purple"
          trend="up"
          subtitle="Open positions"
          loading={loading}
        />
        
        <MetricCard
          title="Win Rate"
          value={`${metrics.winRate.toFixed(1)}%`}
          change={2.3}
          changeType="percentage"
          icon={BarChart3}
          color="green"
          trend="up"
          subtitle="Last 30 days"
          loading={loading}
        />
      </div>

      {/* Secondary Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard
          title="Available Margin"
          value={`₹${metrics.availableMargin.toLocaleString('en-IN')}`}
          icon={Shield}
          color="blue"
          subtitle="Ready to trade"
          loading={loading}
        />
        
        <MetricCard
          title="Portfolio Value"
          value={`₹${metrics.portfolioValue.toLocaleString('en-IN')}`}
          change={1.8}
          changeType="percentage"
          icon={Activity}
          color="purple"
          trend="up"
          subtitle="Total portfolio"
          loading={loading}
        />
        
        <MetricCard
          title="Sharpe Ratio"
          value={metrics.sharpeRatio.toFixed(2)}
          change={0.12}
          icon={Zap}
          color="yellow"
          trend="up"
          subtitle="Risk-adjusted returns"
          loading={loading}
        />
        
        <MetricCard
          title="Max Drawdown"
          value={`₹${Math.abs(metrics.maxDrawdown).toLocaleString('en-IN')}`}
          change={-5.2}
          changeType="percentage"
          icon={Shield}
          color="red"
          trend="down"
          subtitle="Worst peak-to-trough"
          loading={loading}
        />
      </div>

      {/* Content Area */}
      {children && (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
          {children}
        </div>
      )}
    </div>
  );
};

export default DashboardContainer;
