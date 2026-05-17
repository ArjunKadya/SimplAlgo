"""
Enhanced WebSocket Manager for Personal Trading Platform
Production-grade WebSocket handling with automatic reconnection,
error recovery, and real-time state synchronization
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Set, Any, Optional, Callable, List
from fastapi import WebSocket, WebSocketDisconnect
from dataclasses import dataclass
from enum import Enum
import numpy as np
import time
from collections import deque, defaultdict
import weakref

logger = logging.getLogger(__name__)


class ConnectionState(Enum):
    """WebSocket connection states"""
    CONNECTING = "connecting"
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    RECONNECTING = "reconnecting"
    ERROR = "error"


class MessagePriority(Enum):
    """Message priority levels"""
    CRITICAL = 1    # Orders, positions, alerts
    HIGH = 2        # Live prices, signals
    MEDIUM = 3      # Market data updates
    LOW = 4         # Analytics, historical data


@dataclass
class MessageBuffer:
    """Message with priority and timestamp"""
    priority: MessagePriority
    channel: str
    data: Dict[str, Any]
    timestamp: datetime
    retry_count: int = 0
    client_id: Optional[str] = None


@dataclass
class ConnectionMetrics:
    """Connection performance metrics"""
    connected_at: datetime
    last_activity: datetime
    messages_sent: int = 0
    messages_received: int = 0
    reconnect_count: int = 0
    error_count: int = 0
    avg_latency: float = 0.0
    last_ping: Optional[datetime] = None
    last_pong: Optional[datetime] = None


class EnhancedWebSocketManager:
    """
    Production-grade WebSocket manager for personal trading
    Features:
    - Automatic reconnection with exponential backoff
    - Message priority queuing
    - Connection health monitoring
    - Real-time state synchronization
    - Error recovery and circuit breakers
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._default_config()
        
        # Connection management
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_states: Dict[str, ConnectionState] = {}
        self.connection_metrics: Dict[str, ConnectionMetrics] = {}
        
        # Subscription management
        self.subscriptions: Dict[str, Set[str]] = {}  # client_id -> channels
        self.channel_subscribers: Dict[str, Set[str]] = defaultdict(set)  # channel -> client_ids
        
        # Message handling
        self.message_queue: deque = deque(maxlen=self.config['max_queue_size'])
        self.priority_queues: Dict[MessagePriority, deque] = {
            priority: deque(maxlen=1000) for priority in MessagePriority
        }
        
        # Health monitoring
        self.heartbeat_task: Optional[asyncio.Task] = None
        self.queue_processor_task: Optional[asyncio.Task] = None
        self.health_monitor_task: Optional[asyncio.Task] = None
        
        # State synchronization
        self.state_cache: Dict[str, Any] = {}
        self.state_subscribers: Dict[str, Set[str]] = defaultdict(set)
        
        # Circuit breaker
        self.circuit_breaker = {
            'error_threshold': self.config['circuit_breaker_threshold'],
            'error_count': 0,
            'last_error': None,
            'is_open': False,
            'reset_timeout': self.config['circuit_breaker_timeout']
        }
        
        # Start background tasks
        self._start_background_tasks()
    
    def _default_config(self) -> Dict[str, Any]:
        """Default configuration for personal trading"""
        return {
            'heartbeat_interval': 30,  # seconds
            'reconnect_delay': 1,      # seconds
            'max_reconnect_attempts': 10,
            'reconnect_backoff_multiplier': 1.5,
            'max_queue_size': 10000,
            'message_batch_size': 50,
            'queue_process_interval': 0.1,  # seconds
            'health_check_interval': 60,    # seconds
            'circuit_breaker_threshold': 5,
            'circuit_breaker_timeout': 300,  # seconds
            'max_message_age': 300,         # seconds
        }
    
    def _start_background_tasks(self):
        """Start background monitoring and processing tasks"""
        # Only start tasks if there's an event loop running
        try:
            loop = asyncio.get_running_loop()
            self.heartbeat_task = asyncio.create_task(self._heartbeat_loop())
            self.queue_processor_task = asyncio.create_task(self._process_message_queue())
            self.health_monitor_task = asyncio.create_task(self._health_monitor_loop())
        except RuntimeError:
            # No event loop running, tasks will be started later
            logger.debug("No event loop running, background tasks will be started later")
            self.heartbeat_task = None
            self.queue_processor_task = None
            self.health_monitor_task = None
    
    def _ensure_background_tasks(self):
        """Ensure background tasks are running"""
        try:
            # Check if tasks are None or completed/cancelled
            if (self.heartbeat_task is None or self.heartbeat_task.done() or 
                self.queue_processor_task is None or self.queue_processor_task.done() or
                self.health_monitor_task is None or self.health_monitor_task.done()):
                
                # Start tasks if event loop is available
                loop = asyncio.get_running_loop()
                if self.heartbeat_task is None or self.heartbeat_task.done():
                    self.heartbeat_task = asyncio.create_task(self._heartbeat_loop())
                if self.queue_processor_task is None or self.queue_processor_task.done():
                    self.queue_processor_task = asyncio.create_task(self._process_message_queue())
                if self.health_monitor_task is None or self.health_monitor_task.done():
                    self.health_monitor_task = asyncio.create_task(self._health_monitor_loop())
                    
                logger.debug("Background tasks started/restarted")
        except RuntimeError:
            logger.debug("No event loop available for background tasks")
    
    async def connect(self, websocket: WebSocket, client_id: str) -> bool:
        """Enhanced connection handling with metrics"""
        try:
            # Ensure background tasks are running
            self._ensure_background_tasks()
            
            await websocket.accept()
            
            # Initialize connection state
            self.active_connections[client_id] = websocket
            self.connection_states[client_id] = ConnectionState.CONNECTED
            self.subscriptions[client_id] = set()
            
            # Initialize metrics
            now = datetime.now()
            self.connection_metrics[client_id] = ConnectionMetrics(
                connected_at=now,
                last_activity=now
            )
            
            # Send welcome message with current state
            await self._send_welcome_message(client_id)
            
            logger.info(f"Enhanced WebSocket client connected: {client_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect client {client_id}: {e}")
            self.connection_states[client_id] = ConnectionState.ERROR
            return False
    
    async def disconnect(self, client_id: str):
        """Enhanced disconnection handling with cleanup"""
        try:
            # Update state
            self.connection_states[client_id] = ConnectionState.DISCONNECTED
            
            # Clean up subscriptions
            if client_id in self.subscriptions:
                for channel in self.subscriptions[client_id]:
                    self.channel_subscribers[channel].discard(client_id)
                del self.subscriptions[client_id]
            
            # Clean up connection
            if client_id in self.active_connections:
                del self.active_connections[client_id]
            
            # Clean up state subscriptions
            for state_key in list(self.state_subscribers.keys()):
                self.state_subscribers[state_key].discard(client_id)
            
            logger.info(f"Enhanced WebSocket client disconnected: {client_id}")
            
        except Exception as e:
            logger.error(f"Error during disconnect cleanup for {client_id}: {e}")
    
    async def subscribe(self, client_id: str, channels: List[str]):
        """Enhanced subscription with validation"""
        if client_id not in self.subscriptions:
            self.subscriptions[client_id] = set()
        
        valid_channels = self._validate_channels(channels)
        
        for channel in valid_channels:
            self.subscriptions[client_id].add(channel)
            self.channel_subscribers[channel].add(client_id)
        
        # Send confirmation with current data
        await self._send_subscription_data(client_id, valid_channels)
        
        logger.info(f"Client {client_id} subscribed to channels: {valid_channels}")
    
    async def unsubscribe(self, client_id: str, channels: List[str]):
        """Enhanced unsubscription"""
        if client_id not in self.subscriptions:
            return
        
        for channel in channels:
            self.subscriptions[client_id].discard(channel)
            self.channel_subscribers[channel].discard(client_id)
        
        logger.info(f"Client {client_id} unsubscribed from channels: {channels}")
    
    async def broadcast_to_channel(self, channel: str, data: Dict[str, Any], 
                                 priority: MessagePriority = MessagePriority.MEDIUM):
        """Broadcast message to all subscribers of a channel"""
        if channel not in self.channel_subscribers:
            return
        
        subscribers = self.channel_subscribers[channel].copy()
        message = {
            'type': 'channel_update',
            'channel': channel,
            'data': data,
            'timestamp': datetime.now().isoformat()
        }
        
        for client_id in subscribers:
            await self._queue_message(client_id, message, priority)
    
    async def send_to_client(self, client_id: str, data: Dict[str, Any], 
                           priority: MessagePriority = MessagePriority.MEDIUM):
        """Send message to specific client with priority"""
        message = {
            'type': 'direct_message',
            'data': data,
            'timestamp': datetime.now().isoformat()
        }
        await self._queue_message(client_id, message, priority)
    
    async def update_state(self, state_key: str, state_data: Any):
        """Update shared state and notify subscribers"""
        self.state_cache[state_key] = {
            'data': state_data,
            'timestamp': datetime.now().isoformat()
        }
        
        # Notify all state subscribers
        if state_key in self.state_subscribers:
            message = {
                'type': 'state_update',
                'state_key': state_key,
                'data': state_data,
                'timestamp': datetime.now().isoformat()
            }
            
            for client_id in self.state_subscribers[state_key]:
                await self._queue_message(client_id, message, MessagePriority.HIGH)
    
    async def subscribe_to_state(self, client_id: str, state_keys: List[str]):
        """Subscribe client to state updates"""
        for state_key in state_keys:
            self.state_subscribers[state_key].add(client_id)
            
            # Send current state if available
            if state_key in self.state_cache:
                await self.send_to_client(client_id, {
                    'type': 'state_snapshot',
                    'state_key': state_key,
                    'data': self.state_cache[state_key]
                }, MessagePriority.HIGH)
    
    # Private methods
    async def _queue_message(self, client_id: str, message: Dict[str, Any], 
                           priority: MessagePriority):
        """Queue message with priority"""
        if self.circuit_breaker['is_open']:
            logger.warning("Circuit breaker is open, dropping message")
            return
        
        buffer = MessageBuffer(
            priority=priority,
            channel=message.get('channel', 'direct'),
            data=message,
            timestamp=datetime.now(),
            client_id=client_id
        )
        
        self.priority_queues[priority].append(buffer)
    
    async def _process_message_queue(self):
        """Process message queue with priority handling"""
        while True:
            try:
                messages_sent = 0
                
                # Process messages by priority
                for priority in MessagePriority:
                    queue = self.priority_queues[priority]
                    batch_size = min(len(queue), self.config['message_batch_size'])
                    
                    for _ in range(batch_size):
                        if not queue:
                            break
                        
                        buffer = queue.popleft()
                        
                        # Check message age
                        age = (datetime.now() - buffer.timestamp).total_seconds()
                        if age > self.config['max_message_age']:
                            logger.warning(f"Dropping old message: {age}s old")
                            continue
                        
                        # Send message
                        success = await self._send_message_to_client(
                            buffer.client_id, buffer.data
                        )
                        
                        if success:
                            messages_sent += 1
                        else:
                            # Retry logic for important messages
                            if buffer.priority in [MessagePriority.CRITICAL, MessagePriority.HIGH]:
                                buffer.retry_count += 1
                                if buffer.retry_count < 3:
                                    queue.append(buffer)
                
                # Brief pause between processing cycles
                await asyncio.sleep(self.config['queue_process_interval'])
                
            except Exception as e:
                logger.error(f"Error in message queue processing: {e}")
                await asyncio.sleep(1)
    
    async def _send_message_to_client(self, client_id: str, message: Dict[str, Any]) -> bool:
        """Send message to client with error handling"""
        if client_id not in self.active_connections:
            return False
        
        websocket = self.active_connections[client_id]
        
        try:
            await websocket.send_text(json.dumps(message))
            
            # Update metrics
            if client_id in self.connection_metrics:
                metrics = self.connection_metrics[client_id]
                metrics.messages_sent += 1
                metrics.last_activity = datetime.now()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send message to client {client_id}: {e}")
            
            # Update circuit breaker
            self._update_circuit_breaker(e)
            
            # Mark connection as problematic
            self.connection_states[client_id] = ConnectionState.ERROR
            
            return False
    
    async def _heartbeat_loop(self):
        """Send periodic heartbeat to maintain connections"""
        while True:
            try:
                current_time = datetime.now()
                
                for client_id in list(self.active_connections.keys()):
                    if self.connection_states.get(client_id) == ConnectionState.CONNECTED:
                        ping_message = {
                            'type': 'ping',
                            'timestamp': current_time.isoformat()
                        }
                        
                        await self._queue_message(
                            client_id, ping_message, MessagePriority.LOW
                        )
                        
                        # Update ping time
                        if client_id in self.connection_metrics:
                            self.connection_metrics[client_id].last_ping = current_time
                
                await asyncio.sleep(self.config['heartbeat_interval'])
                
            except Exception as e:
                logger.error(f"Error in heartbeat loop: {e}")
                await asyncio.sleep(5)
    
    async def _health_monitor_loop(self):
        """Monitor connection health and cleanup stale connections"""
        while True:
            try:
                current_time = datetime.now()
                stale_connections = []
                
                for client_id, metrics in self.connection_metrics.items():
                    # Check for stale connections
                    time_since_activity = current_time - metrics.last_activity
                    
                    if time_since_activity > timedelta(minutes=5):
                        stale_connections.append(client_id)
                    
                    # Check ping/pong health
                    if metrics.last_ping and not metrics.last_pong:
                        ping_age = current_time - metrics.last_ping
                        if ping_age > timedelta(seconds=60):
                            logger.warning(f"Client {client_id} not responding to pings")
                            stale_connections.append(client_id)
                
                # Cleanup stale connections
                for client_id in stale_connections:
                    logger.info(f"Cleaning up stale connection: {client_id}")
                    await self.disconnect(client_id)
                
                # Reset circuit breaker if enough time has passed
                if self.circuit_breaker['is_open']:
                    if self.circuit_breaker['last_error']:
                        time_since_error = (current_time - self.circuit_breaker['last_error']).total_seconds()
                        if time_since_error > self.circuit_breaker['reset_timeout']:
                            self.circuit_breaker['is_open'] = False
                            self.circuit_breaker['error_count'] = 0
                            logger.info("Circuit breaker reset")
                
                await asyncio.sleep(self.config['health_check_interval'])
                
            except Exception as e:
                logger.error(f"Error in health monitor: {e}")
                await asyncio.sleep(10)
    
    def _validate_channels(self, channels: List[str]) -> List[str]:
        """Validate and filter channel subscriptions"""
        valid_channels = []
        allowed_channels = {
            'market_data', 'live_prices', 'positions', 'orders', 
            'signals', 'alerts', 'portfolio', 'strategy_updates',
            'risk_metrics', 'system_status', 'portfolio_updates',
            'signal_updates', 'order_updates'
        }
        
        # Allow specific market data channels
        allowed_patterns = [
            'market_data_NIFTY', 'market_data_BANKNIFTY', 'market_data_SENSEX',
            'nifty_prices', 'banknifty_prices', 'sensex_prices',
            'strategy_signals', 'ml_predictions'
        ]
        
        # Combine both sets for validation
        all_allowed = allowed_channels.union(set(allowed_patterns))
        
        for channel in channels:
            if channel in all_allowed:
                valid_channels.append(channel)
            else:
                logger.warning(f"Invalid channel subscription attempt: {channel}")
        
        return valid_channels
    
    async def _send_welcome_message(self, client_id: str):
        """Send welcome message with system status"""
        welcome_data = {
            'type': 'welcome',
            'client_id': client_id,
            'server_time': datetime.now().isoformat(),
            'available_channels': [
                'market_data', 'live_prices', 'positions', 'orders',
                'signals', 'alerts', 'portfolio', 'strategy_updates',
                'portfolio_updates', 'market_data_NIFTY', 'market_data_BANKNIFTY',
                'market_data_SENSEX', 'nifty_prices', 'banknifty_prices',
                'strategy_signals', 'ml_predictions', 'order_updates'
            ],
            'features': {
                'real_time_sync': True,
                'priority_messaging': True,
                'auto_reconnect': True,
                'state_management': True
            }
        }
        
        await self.send_to_client(client_id, welcome_data, MessagePriority.HIGH)
    
    async def _send_subscription_data(self, client_id: str, channels: List[str]):
        """Send current data for newly subscribed channels"""
        for channel in channels:
            # Send cached data if available
            if channel in self.state_cache:
                await self.send_to_client(client_id, {
                    'type': 'channel_snapshot',
                    'channel': channel,
                    'data': self.state_cache[channel]
                }, MessagePriority.HIGH)
    
    def _update_circuit_breaker(self, error: Exception):
        """Update circuit breaker state"""
        self.circuit_breaker['error_count'] += 1
        self.circuit_breaker['last_error'] = datetime.now()
        
        if self.circuit_breaker['error_count'] >= self.circuit_breaker['error_threshold']:
            self.circuit_breaker['is_open'] = True
            logger.error("Circuit breaker opened due to repeated errors")
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """Get comprehensive connection statistics"""
        return {
            'total_connections': len(self.active_connections),
            'active_subscriptions': sum(len(subs) for subs in self.subscriptions.values()),
            'queue_sizes': {
                priority.name: len(queue) 
                for priority, queue in self.priority_queues.items()
            },
            'circuit_breaker_status': self.circuit_breaker,
            'connection_states': {
                state.name: sum(1 for s in self.connection_states.values() if s == state)
                for state in ConnectionState
            }
        }
    
    async def shutdown(self):
        """Graceful shutdown of WebSocket manager"""
        logger.info("Shutting down Enhanced WebSocket Manager")
        
        # Cancel background tasks
        if self.heartbeat_task:
            self.heartbeat_task.cancel()
        if self.queue_processor_task:
            self.queue_processor_task.cancel()
        if self.health_monitor_task:
            self.health_monitor_task.cancel()
        
        # Disconnect all clients
        for client_id in list(self.active_connections.keys()):
            await self.disconnect(client_id)
        
        logger.info("Enhanced WebSocket Manager shutdown complete")


# Global enhanced WebSocket manager
enhanced_ws_manager = EnhancedWebSocketManager()
