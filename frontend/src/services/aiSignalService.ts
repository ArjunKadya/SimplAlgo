// AI Signal Service - Connects to FastAPI backend for real-time algorithmic signals
import { apiClient, unwrapApiResponse } from './api/client';

export interface AISignalData {
  id: string;
  symbol: string;
  strategy: string;
  action: 'BUY' | 'SELL' | 'HOLD';
  confidence: number;
  entry_price: number;
  target_price: number;
  stop_loss: number;
  risk_reward_ratio: number;
  probability_score: number;
  signal_strength: 'WEAK' | 'MODERATE' | 'STRONG' | 'VERY_STRONG';
  timeframe: string;
  generated_at: string;
  expires_at: string;
  ai_reasoning: string;
  technical_indicators: {
    rsi: number;
    macd: number;
    bollinger_position: number;
    volume_profile: string;
  };
  market_context: {
    volatility_regime: string;
    trend_strength: number;
    market_phase: string;
  };
}

export interface StrategyPerformance {
  strategy_name: string;
  active: boolean;
  total_signals: number;
  successful_signals: number;
  win_rate: number;
  avg_profit: number;
  max_drawdown: number;
  current_positions: number;
  last_signal: string;
  sharpe_ratio: number;
  allocated_capital: number;
  daily_pnl: number;
}

export interface AutomationConfig {
  enabled: boolean;
  max_positions: number;
  capital_per_trade: number;
  risk_limit_daily: number;
  confidence_threshold: number;
  strategies_enabled: string[];
  auto_execute: boolean;
}

class AISignalService {
  private baseUrl: string;
  private eventSource: EventSource | null = null;
  private callbacks: { [key: string]: Function[] } = {};

  constructor() {
    // Use environment variable or default to localhost
    this.baseUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000';
  }

  // Real-time signal streaming
  subscribeToSignals(callback: (signal: AISignalData) => void): () => void {
    if (!this.callbacks['signals']) {
      this.callbacks['signals'] = [];
    }
    this.callbacks['signals'].push(callback);

    // Start EventSource connection if not already started
    if (!this.eventSource) {
      this.eventSource = new EventSource(`${this.baseUrl}/stream/signals`);
      
      this.eventSource.onmessage = (event) => {
        try {
          const signal: AISignalData = JSON.parse(event.data);
          this.callbacks['signals']?.forEach(cb => cb(signal));
        } catch (error) {
          console.error('Error parsing signal data:', error);
        }
      };

      this.eventSource.onerror = (error) => {
        console.error('EventSource error:', error);
        // Reconnect after 5 seconds
        setTimeout(() => {
          this.reconnectEventSource();
        }, 5000);
      };
    }

    // Return unsubscribe function
    return () => {
      if (this.callbacks['signals']) {
        const index = this.callbacks['signals'].indexOf(callback);
        if (index > -1) {
          this.callbacks['signals'].splice(index, 1);
        }
      }
    };
  }

  private reconnectEventSource() {
    if (this.eventSource) {
      this.eventSource.close();
      this.eventSource = null;
    }
    
    if (this.callbacks['signals']?.length > 0) {
      // Recreate connection if there are active subscribers
      this.eventSource = new EventSource(`${this.baseUrl}/stream/signals`);
      this.setupEventSourceHandlers();
    }
  }

  private setupEventSourceHandlers() {
    if (!this.eventSource) return;

    this.eventSource.onmessage = (event) => {
      try {
        const signal: AISignalData = JSON.parse(event.data);
        this.callbacks['signals']?.forEach(cb => cb(signal));
      } catch (error) {
        console.error('Error parsing signal data:', error);
      }
    };

    this.eventSource.onerror = (error) => {
      console.error('EventSource error:', error);
      setTimeout(() => {
        this.reconnectEventSource();
      }, 5000);
    };
  }

  // Get current active signals
  async getActiveSignals(): Promise<AISignalData[]> {
    try {
      // Use the new signal storage endpoint that provides backward compatibility
      const response = await apiClient.get<AISignalData[]>('/signals/active?limit=50');
      const signals = unwrapApiResponse(response);
      
      // The new endpoint returns an array directly with backward compatibility format
      return Array.isArray(signals) ? signals : [];
    } catch (error) {
      console.error('Error fetching active signals:', error);
      return [];
    }
  }

  // Store AI signal in database
  async storeAISignal(signalData: AISignalData): Promise<boolean> {
    try {
      const response = await apiClient.post<boolean>('/signals/ai', {
        symbol: signalData.symbol,
        strategy: signalData.strategy,
        action: signalData.action,
        confidence: signalData.confidence,
        entry_price: signalData.entry_price,
        target_price: signalData.target_price,
        stop_loss: signalData.stop_loss,
        risk_reward_ratio: signalData.risk_reward_ratio,
        probability_score: signalData.probability_score,
        signal_strength: signalData.signal_strength,
        timeframe: signalData.timeframe,
        ai_reasoning: signalData.ai_reasoning,
        technical_indicators: signalData.technical_indicators,
        market_context: signalData.market_context,
        expires_at: signalData.expires_at
      });

      console.log('AI Signal stored successfully');
      return true;
    } catch (error) {
      console.error('Error storing AI signal:', error);
      return false;
    }
  }

  // Get strategy performance metrics
  async getStrategyPerformance(): Promise<StrategyPerformance[]> {
    try {
      const response = await apiClient.get<StrategyPerformance[]>('/strategies/performance');
      return unwrapApiResponse(response);
    } catch (error) {
      console.error('Error fetching strategy performance:', error);
      return [];
    }
  }

  // Get automation status
  async getAutomationStatus(): Promise<AutomationConfig> {
    try {
      const response = await fetch(`${this.baseUrl}/api/automation/status`);
      if (!response.ok) throw new Error('Failed to fetch automation status');
      return await response.json();
    } catch (error) {
      console.error('Error fetching automation status:', error);
      return {
        enabled: false,
        max_positions: 0,
        capital_per_trade: 0,
        risk_limit_daily: 0,
        confidence_threshold: 75,
        strategies_enabled: [],
        auto_execute: false
      };
    }
  }

  // Update automation configuration
  async updateAutomationConfig(config: Partial<AutomationConfig>): Promise<boolean> {
    try {
      const response = await fetch(`${this.baseUrl}/api/automation/config`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config)
      });
      return response.ok;
    } catch (error) {
      console.error('Error updating automation config:', error);
      return false;
    }
  }

  // Execute signal manually
  async executeSignal(signalId: string, quantity: number): Promise<boolean> {
    try {
      const response = await fetch(`${this.baseUrl}/api/signals/${signalId}/execute`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ quantity })
      });
      return response.ok;
    } catch (error) {
      console.error('Error executing signal:', error);
      return false;
    }
  }

  // Get signal analytics
  async getSignalAnalytics(signalId: string): Promise<any> {
    try {
      const response = await fetch(`${this.baseUrl}/api/signals/${signalId}/analytics`);
      if (!response.ok) throw new Error('Failed to fetch signal analytics');
      return await response.json();
    } catch (error) {
      console.error('Error fetching signal analytics:', error);
      return null;
    }
  }

  // Get historical signal performance
  async getHistoricalPerformance(strategy: string, period: string): Promise<any> {
    try {
      const response = await fetch(`${this.baseUrl}/api/strategies/${strategy}/history?period=${period}`);
      if (!response.ok) throw new Error('Failed to fetch historical performance');
      return await response.json();
    } catch (error) {
      console.error('Error fetching historical performance:', error);
      return null;
    }
  }

  // Start/stop strategy
  async toggleStrategy(strategyName: string, active: boolean): Promise<boolean> {
    try {
      const response = await fetch(`${this.baseUrl}/api/strategies/${strategyName}/toggle`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ active })
      });
      return response.ok;
    } catch (error) {
      console.error('Error toggling strategy:', error);
      return false;
    }
  }

  // Get market status and AI engine health
  async getSystemStatus(): Promise<{
    ai_engine_status: string;
    market_data_status: string;
    execution_engine_status: string;
    last_signal_time: string;
    active_strategies: number;
    system_health: number;
  }> {
    try {
      const response = await fetch(`${this.baseUrl}/api/system/status`);
      if (!response.ok) throw new Error('Failed to fetch system status');
      return await response.json();
    } catch (error) {
      console.error('Error fetching system status:', error);
      return {
        ai_engine_status: 'unknown',
        market_data_status: 'unknown',
        execution_engine_status: 'unknown',
        last_signal_time: '',
        active_strategies: 0,
        system_health: 0
      };
    }
  }

  // Cleanup connections
  disconnect(): void {
    if (this.eventSource) {
      this.eventSource.close();
      this.eventSource = null;
    }
    this.callbacks = {};
  }
}

// Export singleton instance
export const aiSignalService = new AISignalService();

// React hook for using AI signals
import { useState, useEffect } from 'react';

export function useAISignals() {
  const [signals, setSignals] = useState<AISignalData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let unsubscribe: (() => void) | null = null;

    const initializeSignals = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Get initial signals
        const initialSignals = await aiSignalService.getActiveSignals();
        setSignals(initialSignals);
        
        // Subscribe to real-time updates
        unsubscribe = aiSignalService.subscribeToSignals((newSignal) => {
          setSignals(prev => {
            // Replace existing signal or add new one
            const existingIndex = prev.findIndex(s => s.id === newSignal.id);
            if (existingIndex >= 0) {
              const updated = [...prev];
              updated[existingIndex] = newSignal;
              return updated;
            } else {
              return [newSignal, ...prev];
            }
          });
        });
        
        setLoading(false);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
        setLoading(false);
      }
    };

    initializeSignals();

    return () => {
      if (unsubscribe) {
        unsubscribe();
      }
    };
  }, []);

  return { signals, loading, error };
}

export function useStrategyPerformance() {
  const [strategies, setStrategies] = useState<StrategyPerformance[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStrategies = async () => {
      setLoading(true);
      const data = await aiSignalService.getStrategyPerformance();
      setStrategies(data);
      setLoading(false);
    };

    fetchStrategies();
    
    // Refresh every 30 seconds
    const interval = setInterval(fetchStrategies, 30000);
    return () => clearInterval(interval);
  }, []);

  return { strategies, loading };
}
