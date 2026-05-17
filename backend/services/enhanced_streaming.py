"""
Enhanced WebSocket Streaming Service - Aligned with Official ticker.py Example
Based on official PyKiteConnect WebSocket patterns
"""

import logging
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from kiteconnect import KiteTicker
import json

logger = logging.getLogger(__name__)

class EnhancedStreamingService:
    """Enhanced streaming service following official ticker.py patterns"""
    
    def __init__(self, api_key: str, access_token: str):
        self.api_key = api_key
        self.access_token = access_token
        self.kws: Optional[KiteTicker] = None
        self.is_connected = False
        
        # Data storage
        self.live_data: Dict[str, Any] = {}
        self.subscribers: Dict[str, List[Callable]] = {}
        
        # Instrument tokens for major indices
        self.instruments = {
            "NIFTY": 256265,  # NSE:NIFTY 50
            "BANKNIFTY": 260105,  # NSE:NIFTY BANK
            # Add more instrument tokens as needed
        }
        
        self.subscribed_tokens = set()
    
    def initialize_websocket(self):
        """Initialize WebSocket connection following official pattern"""
        try:
            # Create KiteTicker instance - following ticker.py pattern
            self.kws = KiteTicker(self.api_key, self.access_token)
            
            # Set callbacks - exactly as shown in official example
            self.kws.on_ticks = self.on_ticks
            self.kws.on_connect = self.on_connect
            self.kws.on_close = self.on_close
            self.kws.on_error = self.on_error
            self.kws.on_reconnect = self.on_reconnect
            self.kws.on_noreconnect = self.on_noreconnect
            
            logger.info("WebSocket initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing WebSocket: {e}")
            raise
    
    def start_streaming(self):
        """Start WebSocket streaming - following official pattern"""
        try:
            if not self.kws:
                self.initialize_websocket()
            
            # Start the WebSocket connection
            logger.info("Starting WebSocket streaming...")
            self.kws.connect(threaded=True)
            
        except Exception as e:
            logger.error(f"Error starting streaming: {e}")
            raise
    
    def stop_streaming(self):
        """Stop WebSocket streaming"""
        try:
            if self.kws and self.is_connected:
                self.kws.close()
                logger.info("WebSocket streaming stopped")
        except Exception as e:
            logger.error(f"Error stopping streaming: {e}")
    
    # WebSocket callbacks - following official ticker.py pattern
    def on_ticks(self, ws, ticks):
        """Callback for tick data - following official pattern"""
        try:
            for tick in ticks:
                instrument_token = tick.get('instrument_token')
                if instrument_token:
                    # Store tick data
                    self.live_data[str(instrument_token)] = {
                        'instrument_token': instrument_token,
                        'last_price': tick.get('last_price', 0),
                        'change': tick.get('change', 0),
                        'volume': tick.get('volume', 0),
                        'buy_quantity': tick.get('buy_quantity', 0),
                        'sell_quantity': tick.get('sell_quantity', 0),
                        'ohlc': tick.get('ohlc', {}),
                        'timestamp': datetime.now().isoformat(),
                        'mode': tick.get('mode', 'quote')
                    }
                    
                    # Notify subscribers
                    self._notify_subscribers(str(instrument_token), self.live_data[str(instrument_token)])
            
            logger.debug(f"Processed {len(ticks)} ticks")
            
        except Exception as e:
            logger.error(f"Error processing ticks: {e}")
    
    def on_connect(self, ws, response):
        """Callback when WebSocket connects - following official pattern"""
        try:
            self.is_connected = True
            logger.info(f"WebSocket connected: {response}")
            
            # Subscribe to default instruments
            default_tokens = list(self.instruments.values())
            if default_tokens:
                self.subscribe_instruments(default_tokens)
                
        except Exception as e:
            logger.error(f"Error in on_connect: {e}")
    
    def on_close(self, ws, code, reason):
        """Callback when WebSocket closes - following official pattern"""
        self.is_connected = False
        logger.info(f"WebSocket closed: {code} - {reason}")
    
    def on_error(self, ws, code, reason):
        """Callback for WebSocket errors - following official pattern"""
        logger.error(f"WebSocket error: {code} - {reason}")
    
    def on_reconnect(self, ws, attempts_count):
        """Callback when WebSocket reconnects - following official pattern"""
        logger.info(f"WebSocket reconnecting: attempt {attempts_count}")
    
    def on_noreconnect(self, ws):
        """Callback when WebSocket stops reconnecting - following official pattern"""
        logger.warning("WebSocket stopped reconnecting")
        self.is_connected = False
    
    def subscribe_instruments(self, tokens: List[int], mode: str = "quote"):
        """
        Subscribe to instruments - following official pattern
        
        Args:
            tokens: List of instrument tokens
            mode: Subscription mode ('quote', 'ltp', or 'full')
        """
        try:
            if not self.kws or not self.is_connected:
                logger.warning("WebSocket not connected, cannot subscribe")
                return False
            
            # Subscribe to instruments
            self.kws.subscribe(tokens)
            
            # Set mode - following official pattern
            mode_map = {
                'ltp': self.kws.MODE_LTP,
                'quote': self.kws.MODE_QUOTE,
                'full': self.kws.MODE_FULL
            }
            
            if mode in mode_map:
                self.kws.set_mode(mode_map[mode], tokens)
            
            # Track subscribed tokens
            self.subscribed_tokens.update(tokens)
            
            logger.info(f"Subscribed to {len(tokens)} instruments in {mode} mode")
            return True
            
        except Exception as e:
            logger.error(f"Error subscribing to instruments: {e}")
            return False
    
    def unsubscribe_instruments(self, tokens: List[int]):
        """Unsubscribe from instruments - following official pattern"""
        try:
            if not self.kws or not self.is_connected:
                logger.warning("WebSocket not connected, cannot unsubscribe")
                return False
            
            self.kws.unsubscribe(tokens)
            
            # Remove from tracked tokens
            self.subscribed_tokens.difference_update(tokens)
            
            logger.info(f"Unsubscribed from {len(tokens)} instruments")
            return True
            
        except Exception as e:
            logger.error(f"Error unsubscribing from instruments: {e}")
            return False
    
    def subscribe_to_updates(self, instrument_token: str, callback: Callable):
        """Subscribe to updates for a specific instrument"""
        if instrument_token not in self.subscribers:
            self.subscribers[instrument_token] = []
        self.subscribers[instrument_token].append(callback)
    
    def _notify_subscribers(self, instrument_token: str, data: Dict[str, Any]):
        """Notify all subscribers for an instrument"""
        if instrument_token in self.subscribers:
            for callback in self.subscribers[instrument_token]:
                try:
                    callback(data)
                except Exception as e:
                    logger.error(f"Error in subscriber callback: {e}")
    
    def get_live_data(self, instrument_token: Optional[str] = None) -> Dict[str, Any]:
        """Get live data for instrument(s)"""
        if instrument_token:
            return self.live_data.get(instrument_token, {})
        return self.live_data
    
    def get_connection_status(self) -> Dict[str, Any]:
        """Get WebSocket connection status"""
        return {
            "is_connected": self.is_connected,
            "subscribed_tokens": list(self.subscribed_tokens),
            "total_subscriptions": len(self.subscribed_tokens),
            "live_data_count": len(self.live_data),
            "timestamp": datetime.now().isoformat()
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Health check for the streaming service"""
        try:
            # Check if we have recent data
            recent_data = False
            if self.live_data:
                latest_timestamp = max(
                    datetime.fromisoformat(data.get('timestamp', '1970-01-01T00:00:00'))
                    for data in self.live_data.values()
                    if data.get('timestamp')
                )
                # Consider data recent if within last 5 minutes
                recent_data = (datetime.now() - latest_timestamp).total_seconds() < 300
            
            return {
                "status": "healthy" if self.is_connected and recent_data else "degraded",
                "connected": self.is_connected,
                "recent_data": recent_data,
                "subscriptions": len(self.subscribed_tokens),
                "data_points": len(self.live_data),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in health check: {e}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
