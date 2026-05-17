import React, { useState } from 'react';
import { 
  LayoutDashboard, 
  TrendingUp, 
  Brain, 
  Shield, 
  Zap,
  ChevronLeft,
  ChevronRight,
  AlertTriangle
} from 'lucide-react';
import { useTokenManager } from '../token/useTokenManager';

interface SidebarProps {
  isCollapsed: boolean;
  onToggle: () => void;
  activeSection: string;
  onSectionChange: (section: string) => void;
}

// Phase 3: Optimized Navigation for Daily Trader Workflow
const navigation = [
  // 📊 MAIN DASHBOARD (Landing Page)
  {
    id: 'dashboard',
    name: 'Dashboard',
    icon: LayoutDashboard,
    description: 'Live P&L, Positions & Key Metrics',
    badge: 'LIVE',
    primary: true
  },
  
  // 📈 TRADING WORKBENCH (Core Daily Trading)
  {
    id: 'trading-workbench',
    name: 'Trading Workbench',
    icon: TrendingUp,
    description: 'Charts, Orders & Positions',
    badge: 'HOT',
    subItems: [
      { id: 'positions', name: 'Live Positions', description: 'Real-time P&L & Management' },
      { id: 'option-chain', name: 'Option Chain', description: 'NIFTY/BANKNIFTY Options' },
      { id: 'market-depth', name: 'Market Depth', description: 'Order Book & Liquidity' },
      { id: 'technical', name: 'Charts & Analysis', description: 'Technical Indicators' }
    ]
  },

  // 🤖 AI TRADING ENGINE (Automated Intelligence)
  {
    id: 'ai-engine',
    name: 'AI Engine',
    icon: Brain,
    description: 'Live Signals & Automation',
    badge: 'AI',
    subItems: [
      { id: 'ai-dashboard', name: 'AI Dashboard', description: 'Signal Overview & Status' },
      { id: 'ai-strategies', name: 'Strategy Manager', description: 'Live Strategy Execution' },
      { id: 'ai-signals', name: 'Signal Analytics', description: 'ML Predictions & Alerts' },
      { id: 'master-signals', name: 'Master Signal Generator', description: 'Unified Trading Signals' }
    ]
  },

  // 📋 PORTFOLIO & RISK (Performance Tracking)
  {
    id: 'portfolio-risk',
    name: 'Portfolio & Risk',
    icon: Shield,
    description: 'Performance & Risk Analysis',
    subItems: [
      { id: 'portfolio', name: 'Portfolio Analysis', description: 'Holdings & Performance' },
      { id: 'risk-metrics', name: 'Risk Metrics', description: 'Exposure & Limits' },
      { id: 'performance', name: 'Performance Attribution', description: 'Strategy Performance' }
    ]
  },

  // ⚙️ ADVANCED TOOLS (Power User Features)
  {
    id: 'advanced-tools',
    name: 'Advanced Tools',
    icon: Zap,
    description: 'Strategy Building & Analytics',
    subItems: [
      { id: 'token-management', name: 'Token Management', description: 'Zerodha Token & Authentication' },
      { id: 'strategy-builder', name: 'Strategy Builder', description: 'Visual Strategy Creation' },
      { id: 'backtesting', name: 'Backtesting', description: 'Historical Testing' },
      { id: 'quant-analytics', name: 'Quant Analytics', description: 'Alpha158 & ML Models' },
      { id: 'price-alerts', name: 'Price Alerts', description: 'Smart Notifications' }
    ]
  }
];

const ProfessionalSidebar: React.FC<SidebarProps> = ({
  isCollapsed,
  onToggle,
  activeSection,
  onSectionChange
}) => {
  const [expandedItems, setExpandedItems] = useState<string[]>(['trading-workbench']);
  const { tokenStatus } = useTokenManager();

  const toggleExpanded = (itemId: string) => {
    setExpandedItems(prev => 
      prev.includes(itemId) 
        ? prev.filter(id => id !== itemId)
        : [...prev, itemId]
    );
  };

  const handleItemClick = (itemId: string, hasSubItems: boolean) => {
    if (hasSubItems) {
      if (!isCollapsed) {
        toggleExpanded(itemId);
      }
    } else {
      onSectionChange(itemId);
    }
  };

  return (
    <div className={`bg-gray-900 border-r border-gray-800 transition-all duration-300 flex flex-col ${
      isCollapsed ? 'w-16' : 'w-72'
    }`}>
      {/* Header */}
      <div className="p-4 border-b border-gray-800">
        <div className="flex items-center justify-between">
          {!isCollapsed && (
            <div>
              <h1 className="text-xl font-bold text-white">SimplAlgo Pro</h1>
              <p className="text-sm text-gray-400">Quantitative Trading Platform</p>
            </div>
          )}
          <button
            onClick={onToggle}
            className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-gray-400 hover:text-white transition-colors"
          >
            {isCollapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
          </button>
        </div>
      </div>

      {/* Token Alert Banner - Only show when token is invalid and sidebar is expanded */}
      {!isCollapsed && !tokenStatus.isValid && (
        <div className="mx-2 mb-2 p-3 bg-red-900/30 border border-red-500/30 rounded-lg">
          <div className="flex items-center space-x-2">
            <AlertTriangle size={16} className="text-red-400 flex-shrink-0" />
            <div className="flex-1 min-w-0">
              <p className="text-xs font-medium text-red-300">Token Issue Detected</p>
              <p className="text-xs text-red-400 truncate">{tokenStatus.message}</p>
            </div>
          </div>
          <button
            onClick={() => onSectionChange('token-management')}
            className="mt-2 w-full text-xs bg-red-600 hover:bg-red-700 text-white px-2 py-1 rounded transition-colors"
          >
            Fix Token
          </button>
        </div>
      )}

      {/* Navigation */}
      <nav className="flex-1 p-2 space-y-1 overflow-y-auto">
        {navigation.map((item) => {
          const Icon = item.icon;
          const isExpanded = expandedItems.includes(item.id);
          const isActive = activeSection === item.id || 
            item.subItems?.some(sub => activeSection === sub.id);

          return (
            <div key={item.id}>
              {/* Main Item */}
              <button
                onClick={() => handleItemClick(item.id, !!item.subItems)}
                className={`w-full flex items-center justify-between p-3 rounded-lg transition-all duration-200 group ${
                  isActive 
                    ? 'bg-blue-600 text-white shadow-lg' 
                    : 'text-gray-300 hover:bg-gray-800 hover:text-white'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <Icon size={20} className={`${isActive ? 'text-white' : 'text-gray-400 group-hover:text-white'}`} />
                  {!isCollapsed && (
                    <div className="text-left">
                      <div className="flex items-center space-x-2">
                        <span className="font-medium">{item.name}</span>
                        {item.badge && (
                          <span className={`px-2 py-0.5 text-xs rounded-full font-semibold ${
                            item.badge === 'LIVE' 
                              ? 'bg-gradient-to-r from-green-500 to-emerald-500 text-white animate-pulse' 
                              : item.badge === 'AI'
                              ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white'
                              : item.badge === 'HOT'
                              ? 'bg-gradient-to-r from-orange-500 to-red-500 text-white'
                              : 'bg-gradient-to-r from-blue-500 to-indigo-500 text-white'
                          }`}>
                            {item.badge}
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-gray-400 group-hover:text-gray-300">
                        {item.description}
                      </p>
                    </div>
                  )}
                </div>
                
                {!isCollapsed && item.subItems && (
                  <ChevronRight 
                    size={16} 
                    className={`transition-transform duration-200 ${isExpanded ? 'rotate-90' : ''}`}
                  />
                )}
              </button>

              {/* Sub Items */}
              {!isCollapsed && item.subItems && isExpanded && (
                <div className="ml-4 mt-1 space-y-1">
                  {item.subItems.map((subItem) => (
                    <button
                      key={subItem.id}
                      onClick={() => onSectionChange(subItem.id)}
                      className={`w-full flex items-center space-x-3 p-2 rounded-lg transition-all duration-200 ${
                        activeSection === subItem.id
                          ? 'bg-blue-500 text-white'
                          : 'text-gray-400 hover:bg-gray-800 hover:text-white'
                      }`}
                    >
                      <div className="w-2 h-2 rounded-full bg-current opacity-60" />
                      <div className="text-left">
                        <div className="text-sm font-medium">{subItem.name}</div>
                        <div className="text-xs opacity-75">{subItem.description}</div>
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-gray-800">
        {!isCollapsed ? (
          <div className="space-y-2">
            <div className="flex items-center space-x-2 text-sm text-gray-400">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              <span>Market Open</span>
            </div>
            <div className="text-xs text-gray-500">
              NIFTY: 19,876.50 (+0.85%)
            </div>
          </div>
        ) : (
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse mx-auto" />
        )}
      </div>
    </div>
  );
};

export default ProfessionalSidebar;
