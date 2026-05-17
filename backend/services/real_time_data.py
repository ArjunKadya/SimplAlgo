"""
Real-time Market Data Service for SimplAlgo Platform
Integrates with Zerodha Kite Connect for live market data
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from kiteconnect import KiteConnect, KiteTicker

from ..config.zerodha_config import zerodha_config

logger = logging.getLogger(__name__)

class RealTimeDataService:
    """Service for fetching real-time market data from Zerodha Kite"""
    
    def __init__(self, kite_client: KiteConnect):
        self.kite = kite_client
        self.ticker: Optional[KiteTicker] = None
        self.live_data: Dict[str, Any] = {}
        
        # NIFTY/BANKNIFTY instrument tokens (these need to be updated based on current contracts)
        self.instruments = {
            "NIFTY": {
                "spot": "NSE:NIFTY 50",
                "token": 256265  # This needs to be updated
            },
            "BANKNIFTY": {
                "spot": "NSE:NIFTY BANK", 
                "token": 260105  # This needs to be updated
            }
        }
    
    async def get_live_quotes(self, symbols: List[str] = None) -> Dict[str, Any]:
        """Get live quotes for specified symbols"""
        try:
            if not symbols:
                symbols = ["NSE:NIFTY 50", "NSE:NIFTY BANK"]
            
            quotes = self.kite.quote(*symbols)
            
            formatted_quotes = {}
            for symbol, data in quotes.items():
                formatted_quotes[symbol] = {
                    "symbol": symbol,
                    "last_price": data.get("last_price", 0),
                    "change": data.get("net_change", 0),
                    "change_percent": data.get("change", 0),
                    "volume": data.get("volume", 0),
                    "ohlc": data.get("ohlc", {}),
                    "timestamp": datetime.now().isoformat()
                }
            
            return {
                "quotes": formatted_quotes,
                "data_source": "zerodha_live", 
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching live quotes: {e}")
            raise
    
    async def get_live_positions(self) -> Dict[str, Any]:
        """Get live positions from Zerodha"""
        try:
            positions = self.kite.positions()
            
            formatted_positions = []
            for pos in positions.get("net", []):
                if pos["quantity"] != 0:  # Only include non-zero positions
                    formatted_positions.append({
                        "symbol": pos["tradingsymbol"],
                        "exchange": pos["exchange"],
                        "quantity": pos["quantity"],
                        "average_price": pos["average_price"],
                        "current_price": pos["last_price"],
                        "pnl": pos["pnl"],
                        "pnl_percent": (pos["pnl"] / (pos["average_price"] * abs(pos["quantity"])) * 100) if pos["average_price"] else 0,
                        "product": pos["product"],
                        "instrument_type": pos["instrument_type"]
                    })
            
            return {
                "positions": formatted_positions,
                "data_source": "zerodha_live",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching live positions: {e}")
            raise
    
    async def get_live_orders(self) -> Dict[str, Any]:
        """Get live orders from Zerodha"""
        try:
            orders = self.kite.orders()
            
            formatted_orders = []
            for order in orders:
                formatted_orders.append({
                    "order_id": order["order_id"],
                    "symbol": order["tradingsymbol"],
                    "exchange": order["exchange"],
                    "transaction_type": order["transaction_type"],
                    "quantity": order["quantity"],
                    "filled_quantity": order["filled_quantity"],
                    "pending_quantity": order["pending_quantity"],
                    "price": order["price"],
                    "order_type": order["order_type"],
                    "status": order["status"],
                    "order_timestamp": order["order_timestamp"],
                    "exchange_timestamp": order["exchange_timestamp"]
                })
            
            return {
                "orders": formatted_orders,
                "data_source": "zerodha_live",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching live orders: {e}")
            raise
    
    async def get_live_margins(self) -> Dict[str, Any]:
        """Get live margin information"""
        try:
            margins = self.kite.margins()
            
            equity_margin = margins.get("equity", {})
            commodity_margin = margins.get("commodity", {})
            
            return {
                "equity": {
                    "enabled": equity_margin.get("enabled", False),
                    "net": equity_margin.get("net", 0),
                    "available": {
                        "adhoc_margin": equity_margin.get("available", {}).get("adhoc_margin", 0),
                        "cash": equity_margin.get("available", {}).get("cash", 0),
                        "intraday_payin": equity_margin.get("available", {}).get("intraday_payin", 0),
                        "live_balance": equity_margin.get("available", {}).get("live_balance", 0)
                    },
                    "utilised": {
                        "debits": equity_margin.get("utilised", {}).get("debits", 0),
                        "exposure": equity_margin.get("utilised", {}).get("exposure", 0),
                        "m2m_realised": equity_margin.get("utilised", {}).get("m2m_realised", 0),
                        "m2m_unrealised": equity_margin.get("utilised", {}).get("m2m_unrealised", 0)
                    }
                },
                "commodity": {
                    "enabled": commodity_margin.get("enabled", False),
                    "net": commodity_margin.get("net", 0)
                },
                "data_source": "zerodha_live",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching live margins: {e}")
            raise
    
    def start_live_streaming(self, on_tick_callback=None, instruments_list=None, mode="full"):
        """
        Start WebSocket streaming for real-time data
        
        Args:
            on_tick_callback: Callback function for tick data
            instruments_list: List of instrument tokens to subscribe to
            mode: Streaming mode - "ltp", "quote", or "full"
        """
        try:
            if not self.ticker:
                self.ticker = KiteTicker(
                    zerodha_config.API_KEY,
                    self.kite.access_token
                )
            
            def on_ticks(ws, ticks):
                """Handle incoming tick data"""
                for tick in ticks:
                    symbol_token = tick["instrument_token"]
                    
                    # Store comprehensive tick data based on mode
                    tick_data = {
                        "instrument_token": symbol_token,
                        "last_price": tick["last_price"],
                        "timestamp": tick.get("timestamp", datetime.now())
                    }
                    
                    # Add additional fields based on streaming mode
                    if mode in ["quote", "full"]:
                        tick_data.update({
                            "last_quantity": tick.get("last_quantity", 0),
                            "average_price": tick.get("average_price", 0),
                            "volume": tick.get("volume", 0),
                            "buy_quantity": tick.get("buy_quantity", 0),
                            "sell_quantity": tick.get("sell_quantity", 0),
                            "ohlc": {
                                "open": tick.get("ohlc", {}).get("open", 0),
                                "high": tick.get("ohlc", {}).get("high", 0),
                                "low": tick.get("ohlc", {}).get("low", 0),
                                "close": tick.get("ohlc", {}).get("close", 0)
                            },
                            "net_change": tick.get("net_change", 0)
                        })
                    
                    # Add market depth for full mode
                    if mode == "full":
                        tick_data.update({
                            "oi": tick.get("oi", 0),
                            "oi_day_high": tick.get("oi_day_high", 0),
                            "oi_day_low": tick.get("oi_day_low", 0),
                            "depth": tick.get("depth", {"buy": [], "sell": []})
                        })
                    
                    self.live_data[symbol_token] = tick_data
                
                if on_tick_callback:
                    on_tick_callback(ticks)
            
            def on_connect(ws, response):
                """Handle WebSocket connection"""
                logger.info(f"WebSocket connected for live data streaming - Mode: {mode}")
                
                # Use provided instruments or default to NIFTY and BANKNIFTY
                if instruments_list:
                    tokens = instruments_list
                else:
                    tokens = [self.instruments["NIFTY"]["token"], self.instruments["BANKNIFTY"]["token"]]
                
                # Subscribe to tokens
                ws.subscribe(tokens)
                
                # Set appropriate mode
                if mode == "ltp":
                    ws.set_mode(ws.MODE_LTP, tokens)
                elif mode == "quote":
                    ws.set_mode(ws.MODE_QUOTE, tokens)
                else:  # full
                    ws.set_mode(ws.MODE_FULL, tokens)
                
                logger.info(f"Subscribed to {len(tokens)} instruments in {mode} mode")
            
            def on_close(ws, code, reason):
                """Handle WebSocket disconnection"""
                logger.warning(f"WebSocket disconnected: {code} - {reason}")
                
                # Implement auto-reconnection logic
                if code != 1000:  # Not a normal closure
                    logger.info("Attempting to reconnect WebSocket...")
                    # Could implement exponential backoff here
            
            def on_error(ws, code, reason):
                """Handle WebSocket errors"""
                logger.error(f"WebSocket error: {code} - {reason}")
            
            self.ticker.on_ticks = on_ticks
            self.ticker.on_connect = on_connect
            self.ticker.on_close = on_close
            self.ticker.on_error = on_error
            
            # Start streaming in a separate thread
            self.ticker.connect(threaded=True)
            logger.info(f"Started live data streaming in {mode} mode")
            
            return {
                "status": "streaming_started",
                "mode": mode,
                "instruments_count": len(instruments_list) if instruments_list else 2,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error starting live streaming: {e}")
            raise
    
    def stop_live_streaming(self):
        """Stop WebSocket streaming"""
        try:
            if self.ticker and self.ticker.is_connected():
                self.ticker.close()
                logger.info("Stopped live data streaming")
        except Exception as e:
            logger.error(f"Error stopping live streaming: {e}")
    
    async def get_market_status(self) -> Dict[str, Any]:
        """Get current market status"""
        try:
            # Get profile to check market status
            profile = self.kite.profile()
            profile_data = profile if isinstance(profile, dict) else {}
            
            return {
                "market_open": True,  # This needs to be calculated based on time
                "user_id": profile_data.get("user_id", ""),
                "user_name": profile_data.get("user_name", ""),
                "email": profile_data.get("email", ""),
                "broker": profile_data.get("broker", ""),
                "exchanges": profile_data.get("exchanges", []),
                "data_source": "zerodha_live",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching market status: {e}")
            raise

# Global instance
_real_time_service: Optional[RealTimeDataService] = None

def get_real_time_service(kite_client: Optional[KiteConnect] = None) -> Optional[RealTimeDataService]:
    """Get or create real-time data service instance"""
    global _real_time_service
    
    if kite_client and not _real_time_service:
        _real_time_service = RealTimeDataService(kite_client)
    
    return _real_time_service
