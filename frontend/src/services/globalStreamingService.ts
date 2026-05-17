/**
 * Global Real-time Data Streaming Service
 * Manages WebSocket connections and data distribution across components
 */

import { webSocketService } from './api/enhanced_websocket';
import { store } from '../store';
import { setConnectionStatus, updateStreamingData } from '../store/slices/streamingSlice';

export interface StreamingConfig {
  symbols: string[];
  channels: string[];
  autoReconnect: boolean;
  updateInterval: number;
}

export interface MarketUpdate {
  symbol: string;
  ltp: number;
  change: number;
  change_percent: number;
  volume: number;
  timestamp: string;
}

export interface PortfolioUpdate {
  total_value: number;
  day_pnl: number;
  day_pnl_percent: number;
  available_margin: number;
  used_margin: number;
  utilization: number;
  timestamp: string;
}

export interface SignalUpdate {
  signal_id: string;
  strategy: string;
  symbol: string;
  action: 'BUY' | 'SELL' | 'WAIT';
  confidence: number;
  timestamp: string;
}

class GlobalStreamingService {
  private isInitialized = false;
  private subscriptions = new Map<string, Set<(data: any) => void>>();
  private config: StreamingConfig = {
    symbols: ['NIFTY', 'BANKNIFTY', 'SENSEX'],
    channels: ['market_data', 'portfolio_updates', 'signals', 'order_updates'],
    autoReconnect: true,
    updateInterval: 1000
  };

  /**
   * Initialize global streaming service
   */
  async initialize(config?: Partial<StreamingConfig>) {
    if (this.isInitialized) {
      console.log('🔄 Streaming service already initialized');
      return;
    }

    try {
      // Update config if provided
      if (config) {
        this.config = { ...this.config, ...config };
      }

      console.log('🚀 Initializing global streaming service...');

      // Update connection status
      store.dispatch(setConnectionStatus({
        status: 'connecting',
        clientId: `global_${Date.now()}`
      }));

      // Connect to WebSocket
      await webSocketService.connect();

      // Subscribe to core data streams
      this.setupCoreSubscriptions();

      // Mark as initialized
      this.isInitialized = true;

      // Update connection status
      store.dispatch(setConnectionStatus({
        status: 'connected',
        clientId: `global_${Date.now()}`,
        connectedAt: new Date().toISOString()
      }));

      console.log('✅ Global streaming service initialized successfully');
    } catch (error) {
      console.error('❌ Failed to initialize streaming service:', error);
      
      store.dispatch(setConnectionStatus({
        status: 'failed',
        clientId: `global_${Date.now()}`,
        error: error instanceof Error ? error.message : 'Initialization failed'
      }));

      throw error;
    }
  }

  /**
   * Setup core data subscriptions
   */
  private setupCoreSubscriptions() {
    // Market data subscriptions
    this.config.symbols.forEach(symbol => {
      webSocketService.subscribe(`market_data_${symbol}`, (data: MarketUpdate) => {
        // Update Redux store
        store.dispatch(updateStreamingData({
          channel: `market_data_${symbol}`,
          data,
          timestamp: new Date().toISOString()
        }));

        // Notify local subscribers
        this.notifySubscribers(`market_data_${symbol}`, data);
        this.notifySubscribers('market_data', data); // General market data channel
      });
    });

    // Portfolio updates
    webSocketService.subscribe('portfolio_updates', (data: PortfolioUpdate) => {
      store.dispatch(updateStreamingData({
        channel: 'portfolio_updates',
        data,
        timestamp: new Date().toISOString()
      }));
      this.notifySubscribers('portfolio_updates', data);
    });

    // Signal updates
    webSocketService.subscribe('signal_updates', (data: SignalUpdate) => {
      store.dispatch(updateStreamingData({
        channel: 'signal_updates',
        data,
        timestamp: new Date().toISOString()
      }));
      this.notifySubscribers('signal_updates', data);
    });

    // Order updates
    webSocketService.subscribe('order_updates', (data: any) => {
      store.dispatch(updateStreamingData({
        channel: 'order_updates',
        data,
        timestamp: new Date().toISOString()
      }));
      this.notifySubscribers('order_updates', data);
    });

    console.log('📡 Core subscriptions established');
  }

  /**
   * Subscribe to a specific data channel
   */
  subscribe(channel: string, callback: (data: any) => void): () => void {
    if (!this.subscriptions.has(channel)) {
      this.subscriptions.set(channel, new Set());
    }

    this.subscriptions.get(channel)!.add(callback);

    // Return unsubscribe function
    return () => {
      const subscribers = this.subscriptions.get(channel);
      if (subscribers) {
        subscribers.delete(callback);
        if (subscribers.size === 0) {
          this.subscriptions.delete(channel);
        }
      }
    };
  }

  /**
   * Notify all subscribers of a channel
   */
  private notifySubscribers(channel: string, data: any) {
    const subscribers = this.subscriptions.get(channel);
    if (subscribers) {
      subscribers.forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error(`Error in ${channel} subscriber:`, error);
        }
      });
    }
  }

  /**
   * Add symbols to streaming
   */
  addSymbols(symbols: string[]) {
    symbols.forEach(symbol => {
      if (!this.config.symbols.includes(symbol)) {
        this.config.symbols.push(symbol);
        
        // Subscribe to new symbol if already initialized
        if (this.isInitialized) {
          webSocketService.subscribe(`market_data_${symbol}`, (data: MarketUpdate) => {
            store.dispatch(updateStreamingData({
              channel: `market_data_${symbol}`,
              data,
              timestamp: new Date().toISOString()
            }));
            this.notifySubscribers(`market_data_${symbol}`, data);
            this.notifySubscribers('market_data', data);
          });
        }
      }
    });
  }

  /**
   * Remove symbols from streaming
   */
  removeSymbols(symbols: string[]) {
    symbols.forEach(symbol => {
      const index = this.config.symbols.indexOf(symbol);
      if (index > -1) {
        this.config.symbols.splice(index, 1);
        
        // Unsubscribe if initialized
        if (this.isInitialized) {
          webSocketService.unsubscribe(`market_data_${symbol}`);
        }
      }
    });
  }

  /**
   * Get current streaming status
   */
  getStatus() {
    return {
      isInitialized: this.isInitialized,
      connectionStatus: store.getState().streaming?.connection?.status || 'disconnected',
      subscribedSymbols: this.config.symbols,
      activeSubscriptions: Array.from(this.subscriptions.keys()),
      config: this.config
    };
  }

  /**
   * Cleanup and disconnect
   */
  async cleanup() {
    try {
      console.log('🧹 Cleaning up streaming service...');

      // Clear all subscriptions
      this.subscriptions.clear();

      // Disconnect WebSocket
      await webSocketService.disconnect();

      // Update status
      store.dispatch(setConnectionStatus({
        status: 'disconnected',
        clientId: `global_${Date.now()}`,
        disconnectedAt: new Date().toISOString()
      }));

      this.isInitialized = false;
      console.log('✅ Streaming service cleanup complete');
    } catch (error) {
      console.error('❌ Error during cleanup:', error);
    }
  }

  /**
   * Simulate market data for testing (when real WebSocket is not available)
   */
  startSimulation() {
    if (!this.isInitialized) {
      console.warn('⚠️ Cannot start simulation - service not initialized');
      return;
    }

    console.log('🎲 Starting market data simulation...');

    const simulate = () => {
      this.config.symbols.forEach(symbol => {
        const basePrice = symbol === 'NIFTY' ? 20000 : symbol === 'BANKNIFTY' ? 44000 : 67000;
        const change = (Math.random() - 0.5) * 100;
        const price = basePrice + change;
        
        const simulatedData: MarketUpdate = {
          symbol,
          ltp: price,
          change: change,
          change_percent: (change / basePrice) * 100,
          volume: Math.floor(Math.random() * 1000000),
          timestamp: new Date().toISOString()
        };

        this.notifySubscribers(`market_data_${symbol}`, simulatedData);
        this.notifySubscribers('market_data', simulatedData);
      });

      // Simulate portfolio update
      const portfolioData: PortfolioUpdate = {
        total_value: 1000000 + Math.random() * 10000,
        day_pnl: (Math.random() - 0.5) * 5000,
        day_pnl_percent: (Math.random() - 0.5) * 2,
        available_margin: 75000 + Math.random() * 10000,
        used_margin: 125000 + Math.random() * 5000,
        utilization: 60 + Math.random() * 20,
        timestamp: new Date().toISOString()
      };

      this.notifySubscribers('portfolio_updates', portfolioData);
    };

    // Start simulation interval
    setInterval(simulate, this.config.updateInterval);
    simulate(); // Initial call
  }
}

// Export singleton instance
export const globalStreamingService = new GlobalStreamingService();

// Export hook for easy component usage
export const useGlobalStreaming = () => {
  return {
    subscribe: globalStreamingService.subscribe.bind(globalStreamingService),
    addSymbols: globalStreamingService.addSymbols.bind(globalStreamingService),
    removeSymbols: globalStreamingService.removeSymbols.bind(globalStreamingService),
    getStatus: globalStreamingService.getStatus.bind(globalStreamingService)
  };
};

export default globalStreamingService;
