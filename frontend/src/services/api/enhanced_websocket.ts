/**
 * Enhanced WebSocket Service for Real-time Data
 * Production-grade WebSocket handling with automatic reconnection,
 * error recovery, and state synchronization
 */

// ================================
// ENHANCED WEBSOCKET SERVICE
// ================================

interface ConnectionMetrics {
  connectedAt: Date;
  lastActivity: Date;
  messagesSent: number;
  messagesReceived: number;
  reconnectCount: number;
  errorCount: number;
  avgLatency: number;
}

interface MessageBuffer {
  id: string;
  message: any;
  timestamp: Date;
  priority: 'HIGH' | 'MEDIUM' | 'LOW';
  retryCount: number;
}

export class EnhancedWebSocketService {
  private ws: WebSocket | null = null;
  private subscribers: Map<string, Set<(data: any) => void>> = new Map();
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 10;
  private reconnectDelay = 1000;
  private subscriptions: Set<string> = new Set();
  private isConnecting = false;
  private connectionPromise: Promise<void> | null = null;
  
  // Enhanced features
  private messageBuffer: MessageBuffer[] = [];
  private connectionMetrics: ConnectionMetrics;
  private heartbeatInterval: NodeJS.Timeout | null = null;
  private reconnectTimeout: NodeJS.Timeout | null = null;
  private lastPingTime: Date | null = null;
  private stateCache: Map<string, any> = new Map();
  private isOnline = navigator.onLine;

  // Configuration
  private config = {
    url: process.env.REACT_APP_WS_URL || 'ws://localhost:8000/ws/live-data/frontend-client',
    heartbeatInterval: 30000,
    reconnectMultiplier: 1.5,
    maxReconnectDelay: 30000,
    messageTimeout: 10000, // Reduced timeout
    bufferSize: 1000,
    enableCompression: false, // Disable compression for debugging
    connectionTimeout: 10000, // Add connection timeout
  };

  constructor() {
    this.connectionMetrics = {
      connectedAt: new Date(),
      lastActivity: new Date(),
      messagesSent: 0,
      messagesReceived: 0,
      reconnectCount: 0,
      errorCount: 0,
      avgLatency: 0,
    };

    // Listen for online/offline events
    window.addEventListener('online', () => {
      this.isOnline = true;
      if (!this.isConnected()) {
        this.connect();
      }
    });

    window.addEventListener('offline', () => {
      this.isOnline = false;
    });

    // Handle page visibility changes
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible' && !this.isConnected()) {
        this.connect();
      }
    });
  }

  /**
   * Test WebSocket connection with minimal setup
   */
  async testConnection(): Promise<boolean> {
    return new Promise((resolve) => {
      try {
        console.log('🧪 Testing WebSocket connection to:', this.config.url);
        const testWs = new WebSocket(this.config.url);
        
        const testTimeout = setTimeout(() => {
          console.error('❌ Test connection timeout');
          testWs.close();
          resolve(false);
        }, 10000);
        
        testWs.onopen = () => {
          console.log('✅ Test WebSocket connection successful');
          clearTimeout(testTimeout);
          testWs.close();
          resolve(true);
        };
        
        testWs.onerror = (error) => {
          console.error('❌ Test WebSocket error:', error);
          clearTimeout(testTimeout);
          resolve(false);
        };
        
        testWs.onclose = (event) => {
          console.log('🔌 Test WebSocket closed:', event.code, event.reason);
          if (event.code === 1000) {
            resolve(true); // Normal closure
          }
        };
        
      } catch (error) {
        console.error('❌ Test connection failed:', error);
        resolve(false);
      }
    });
  }

  /**
   * Enhanced connection with automatic retry and error handling
   */
  async connect(): Promise<void> {
    if (this.ws?.readyState === WebSocket.OPEN) {
      return Promise.resolve();
    }

    if (this.isConnecting && this.connectionPromise) {
      return this.connectionPromise;
    }

    // Check if we're online
    if (!this.isOnline) {
      throw new Error('Device is offline');
    }

    this.isConnecting = true;
    this.connectionPromise = new Promise((resolve, reject) => {
      try {
        // Apply compression if supported
        const protocols = this.config.enableCompression ? ['compression'] : [];
        this.ws = new WebSocket(this.config.url, protocols);
        
        const connectTimeout = setTimeout(() => {
          if (this.ws?.readyState !== WebSocket.OPEN) {
            console.error(`WebSocket connection timeout after ${this.config.connectionTimeout / 1000} seconds`);
            this.ws?.close();
            this.isConnecting = false;
            reject(new Error('WebSocket connection timeout'));
          }
        }, this.config.connectionTimeout);

        this.ws.onopen = () => {
          clearTimeout(connectTimeout);
          console.log('Enhanced WebSocket connected');
          this.isConnecting = false;
          this.reconnectAttempts = 0;
          
          // Update metrics
          this.connectionMetrics.connectedAt = new Date();
          this.connectionMetrics.lastActivity = new Date();
          
          // Add small delay before setting up subscriptions
          setTimeout(() => {
            this.setupHeartbeat();
            this.resubscribeAll();
            this.processMessageBuffer();
          }, 500); // 500ms delay
          
          resolve();
        };

        this.ws.onmessage = (event) => {
          this.handleMessage(event);
        };

        this.ws.onclose = (event) => {
          clearTimeout(connectTimeout);
          console.log('Enhanced WebSocket disconnected:', event.code, event.reason);
          this.isConnecting = false;
          this.cleanup();
          this.handleDisconnection(event);
        };

        this.ws.onerror = (error) => {
          clearTimeout(connectTimeout);
          console.error('Enhanced WebSocket error:', error);
          this.isConnecting = false;
          this.connectionMetrics.errorCount++;
          reject(error);
        };

      } catch (error) {
        this.isConnecting = false;
        reject(error);
      }
    });

    return this.connectionPromise;
  }

  /**
   * Enhanced disconnection handling
   */
  disconnect(): void {
    this.cleanup();
    if (this.ws) {
      this.ws.close(1000, 'Client disconnect');
      this.ws = null;
    }
    this.subscribers.clear();
    this.subscriptions.clear();
    this.stateCache.clear();
  }

  /**
   * Check if WebSocket is connected
   */
  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }

  /**
   * Subscribe to a channel with enhanced error handling
   */
  async subscribe(channel: string, callback: (data: any) => void): Promise<void> {
    // Add to local subscriptions
    if (!this.subscribers.has(channel)) {
      this.subscribers.set(channel, new Set());
    }
    this.subscribers.get(channel)!.add(callback);

    // Send subscription request to server
    if (this.isConnected()) {
      try {
        await this.sendMessage({
          type: 'subscribe',
          channels: [channel]
        });
        this.subscriptions.add(channel);
        console.log(`✅ Successfully subscribed to channel: ${channel}`);
      } catch (error) {
        console.error(`❌ Failed to subscribe to channel ${channel}:`, error);
      }
    } else {
      // Buffer the subscription for when we reconnect
      this.subscriptions.add(channel);
      console.log(`📦 Buffered subscription for channel: ${channel}`);
    }
  }

  /**
   * Unsubscribe from a channel
   */
  async unsubscribe(channel: string, callback?: (data: any) => void): Promise<void> {
    if (this.subscribers.has(channel)) {
      if (callback) {
        this.subscribers.get(channel)!.delete(callback);
        if (this.subscribers.get(channel)!.size === 0) {
          this.subscribers.delete(channel);
          this.subscriptions.delete(channel);
        }
      } else {
        this.subscribers.delete(channel);
        this.subscriptions.delete(channel);
      }
    }

    // Send unsubscription request to server
    if (this.isConnected() && !this.subscribers.has(channel)) {
      await this.sendMessage({
        type: 'unsubscribe',
        channels: [channel]
      });
    }
  }

  /**
   * Send message with buffering support
   */
  async sendMessage(message: any, shouldBuffer: boolean = true): Promise<void> {
    if (this.isConnected()) {
      try {
        this.ws!.send(JSON.stringify(message));
        this.connectionMetrics.messagesSent++;
        this.connectionMetrics.lastActivity = new Date();
      } catch (error) {
        console.error('Failed to send WebSocket message:', error);
        if (shouldBuffer) {
          this.bufferMessage(message);
        }
        throw error;
      }
    } else {
      if (shouldBuffer) {
        this.bufferMessage(message);
      } else {
        throw new Error('WebSocket not connected');
      }
    }
  }

  /**
   * Get cached state for a channel
   */
  getCachedState(channel: string): any {
    return this.stateCache.get(channel);
  }

  /**
   * Get connection metrics
   */
  getConnectionMetrics(): ConnectionMetrics {
    return { ...this.connectionMetrics };
  }

  /**
   * Get connection status
   */
  getConnectionStatus(): {
    connected: boolean;
    reconnectAttempts: number;
    lastActivity: Date;
    bufferSize: number;
  } {
    return {
      connected: this.isConnected(),
      reconnectAttempts: this.reconnectAttempts,
      lastActivity: this.connectionMetrics.lastActivity,
      bufferSize: this.messageBuffer.length,
    };
  }

  // Private methods

  /**
   * Cleanup internal state and timers
   */
  private cleanup(): void {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
      this.heartbeatInterval = null;
    }
    
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }
  }

  /**
   * Enhanced message handling with error recovery
   */
  private handleMessage(event: MessageEvent): void {
    try {
      this.connectionMetrics.messagesReceived++;
      this.connectionMetrics.lastActivity = new Date();

      const message = JSON.parse(event.data);
      
      // Handle different message types
      switch (message.type) {
        case 'welcome':
          this.handleWelcomeMessage(message);
          break;
        case 'pong':
          this.handlePongMessage(message);
          break;
        case 'channel_update':
          this.handleChannelUpdate(message);
          break;
        case 'state_update':
          this.handleStateUpdate(message);
          break;
        case 'error':
          this.handleErrorMessage(message);
          break;
        default:
          this.notifySubscribers(message.channel || 'default', message);
      }
    } catch (error) {
      console.error('Error handling WebSocket message:', error);
      this.connectionMetrics.errorCount++;
    }
  }

  /**
   * Handle welcome message from server
   */
  private handleWelcomeMessage(message: any): void {
    console.log('Received welcome message:', message);
    // Server sends available channels and features
    if (message.available_channels) {
      // Could update UI with available channels
    }
  }

  /**
   * Handle pong response and calculate latency
   */
  private handlePongMessage(message: any): void {
    if (this.lastPingTime) {
      const latency = Date.now() - this.lastPingTime.getTime();
      this.connectionMetrics.avgLatency = 
        (this.connectionMetrics.avgLatency + latency) / 2;
    }
  }

  /**
   * Handle channel updates
   */
  private handleChannelUpdate(message: any): void {
    const { channel, data } = message;
    
    // Cache the data
    this.stateCache.set(channel, {
      data,
      timestamp: new Date(message.timestamp)
    });
    
    // Notify subscribers
    this.notifySubscribers(channel, data);
  }

  /**
   * Handle state updates
   */
  private handleStateUpdate(message: any): void {
    const { state_key, data } = message;
    
    // Update state cache
    this.stateCache.set(state_key, {
      data,
      timestamp: new Date(message.timestamp)
    });
    
    // Notify state subscribers
    this.notifySubscribers(`state:${state_key}`, data);
  }

  /**
   * Handle error messages from server
   */
  private handleErrorMessage(message: any): void {
    console.error('Server error:', message);
    this.connectionMetrics.errorCount++;
    
    // Notify error subscribers
    this.notifySubscribers('error', message);
  }

  /**
   * Notify subscribers of data updates
   */
  private notifySubscribers(channel: string, data: any): void {
    const channelSubscribers = this.subscribers.get(channel);
    if (channelSubscribers) {
      channelSubscribers.forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error(`Error in subscriber callback for channel ${channel}:`, error);
        }
      });
    }
  }

  /**
   * Enhanced disconnection handling with automatic reconnection
   */
  private handleDisconnection(event?: CloseEvent): void {
    console.log('🔌 Handling WebSocket disconnection');
    
    // Don't reconnect if it was a clean close or we're offline
    if (event?.code === 1000 || !this.isOnline) {
      console.log('🛑 Clean disconnect or offline - not reconnecting');
      return;
    }

    // Don't reconnect if it's a connection refused or server error
    if (event?.code === 1006 || event?.code === 1005) {
      console.log('⚠️ Connection error detected - waiting before retry');
    }

    // Attempt reconnection with exponential backoff
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      const delay = Math.min(
        this.reconnectDelay * Math.pow(this.config.reconnectMultiplier, this.reconnectAttempts),
        this.config.maxReconnectDelay
      );

      console.log(`🔄 Attempting to reconnect in ${delay}ms (attempt ${this.reconnectAttempts + 1}/${this.maxReconnectAttempts})`);
      
      this.reconnectTimeout = setTimeout(() => {
        this.reconnectAttempts++;
        this.connectionMetrics.reconnectCount++;
        
        this.connect().catch(error => {
          console.error('💥 Reconnection failed:', error);
          // Wait a bit longer before next attempt
          setTimeout(() => {
            this.handleDisconnection();
          }, 2000);
        });
      }, delay);
    } else {
      console.error('Max reconnection attempts reached');
      this.notifySubscribers('connection_failed', {
        reason: 'Max reconnection attempts reached',
        attempts: this.reconnectAttempts
      });
    }
  }

  /**
   * Setup heartbeat to maintain connection
   */
  private setupHeartbeat(): void {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
    }

    this.heartbeatInterval = setInterval(() => {
      if (this.isConnected()) {
        this.lastPingTime = new Date();
        this.sendMessage({ type: 'ping', timestamp: this.lastPingTime.toISOString() }, false);
      }
    }, this.config.heartbeatInterval);
  }

  /**
   * Resubscribe to all channels after reconnection
   */
  private async resubscribeAll(): Promise<void> {
    if (this.subscriptions.size > 0) {
      try {
        const channels = Array.from(this.subscriptions);
        console.log(`🔄 Resubscribing to ${channels.length} channels:`, channels);
        
        await this.sendMessage({
          type: 'subscribe',
          channels: channels
        }, false);
        
        console.log(`✅ Resubscribed to ${this.subscriptions.size} channels successfully`);
      } catch (error) {
        console.error('❌ Failed to resubscribe to channels:', error);
        // Buffer the subscription request for retry
        this.bufferMessage({
          type: 'subscribe',
          channels: Array.from(this.subscriptions)
        }, 'HIGH');
      }
    } else {
      console.log('📝 No subscriptions to restore');
    }
  }

  /**
   * Process buffered messages after reconnection
   */
  private processMessageBuffer(): void {
    console.log(`Processing ${this.messageBuffer.length} buffered messages`);
    
    // Sort by priority and timestamp
    this.messageBuffer.sort((a, b) => {
      const priorityOrder = { HIGH: 1, MEDIUM: 2, LOW: 3 };
      const priorityDiff = priorityOrder[a.priority] - priorityOrder[b.priority];
      
      if (priorityDiff !== 0) return priorityDiff;
      return a.timestamp.getTime() - b.timestamp.getTime();
    });

    // Send buffered messages
    const messagesToSend = this.messageBuffer.splice(0, 50); // Process in batches
    
    for (const bufferedMessage of messagesToSend) {
      if (this.isConnected()) {
        this.sendMessage(bufferedMessage.message, false); // Don't buffer again
      }
    }
  }

  /**
   * Buffer message for later sending
   */
  private bufferMessage(message: any, priority: 'HIGH' | 'MEDIUM' | 'LOW' = 'MEDIUM'): void {
    if (this.messageBuffer.length >= this.config.bufferSize) {
      // Remove oldest low-priority message
      const lowPriorityIndex = this.messageBuffer.findIndex(m => m.priority === 'LOW');
      if (lowPriorityIndex !== -1) {
        this.messageBuffer.splice(lowPriorityIndex, 1);
      } else {
        this.messageBuffer.shift(); // Remove oldest message
      }
    }

    this.messageBuffer.push({
      id: Date.now().toString(),
      message,
      timestamp: new Date(),
      priority,
      retryCount: 0
    });
  }
}

// ================================
// MOCK WEBSOCKET FOR TESTING
// ================================

export function createTestWebSocket(): EnhancedWebSocketService {
  const testService = new EnhancedWebSocketService();
  
  // Override connect method for testing/demo
  testService.connect = async () => {
    console.log('Test WebSocket connected (using historical data simulation)');
    return Promise.resolve();
  };

  // Historical data simulation for development/testing
  setInterval(() => {
    if (testService.isConnected()) {
      // Historical simulation available for development use
      // This would normally fetch from historical API instead
    }
  }, 1000);

  return testService;
}

/**
 * Check if WebSocket is supported
 */
export function isWebSocketSupported(): boolean {
  return typeof WebSocket !== 'undefined';
}

// Global instance
export const webSocketService = new EnhancedWebSocketService();

// For backward compatibility
export const WebSocketService = EnhancedWebSocketService;
export type { EnhancedWebSocketService as WebSocketServiceType };
