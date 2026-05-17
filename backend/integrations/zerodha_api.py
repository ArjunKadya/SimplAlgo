"""
Zerodha Kite API Integration for NIFTY/BANKNIFTY F&O Trading

Handles authentication, order management, and real-time data streaming
for the quantitative trading system.
"""

import asyncio
import logging
import json
from typing import Dict, List, Optional, Any, Callable, Set
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

from kiteconnect import KiteConnect, KiteTicker
from kiteconnect.exceptions import KiteException

from ..core.strategy_engine import OrderType, Position, Trade
from ..core.market_data import IndexContract, InstrumentType, OptionType


class OrderStatus(Enum):
    """Order status types"""
    PENDING = "PENDING"
    OPEN = "OPEN" 
    COMPLETE = "COMPLETE"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


@dataclass
class OrderResponse:
    """Order response from broker"""
    order_id: str
    status: OrderStatus
    message: str
    timestamp: datetime


@dataclass
class BrokerPosition:
    """Position from broker"""
    tradingsymbol: str
    exchange: str
    quantity: int
    average_price: float
    last_price: float
    pnl: float
    product: str
    instrument_token: int


class ZerodhaIntegration:
    """
    Complete Zerodha Kite API integration for F&O trading
    """
    
    def __init__(self, api_key: str, api_secret: str, user_id: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.user_id = user_id
        
        self.kite: Optional[KiteConnect] = None
        self.ticker: Optional[KiteTicker] = None
        self.access_token: Optional[str] = None
        self.request_token: Optional[str] = None
        
        # Instrument mapping
        self.instruments_map: Dict[str, Any] = {}
        self.subscribed_tokens: Set[int] = set()
        
        # Order tracking
        self.pending_orders: Dict[str, Any] = {}
        self.order_callbacks: List[Callable] = []
        
        self.logger = logging.getLogger(__name__)
        
        # Initialize Kite Connect
        self._initialize_kite()
    
    def _initialize_kite(self):
        """Initialize KiteConnect instance"""
        try:
            self.kite = KiteConnect(api_key=self.api_key)
            self.logger.info("KiteConnect initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize KiteConnect: {e}")
            raise
    
    def get_login_url(self) -> str:
        """Get login URL for manual authentication"""
        if not self.kite:
            raise ValueError("KiteConnect not initialized")
        return self.kite.login_url()
    
    def complete_authentication(self, request_token: str) -> bool:
        """Complete authentication with request token"""
        try:
            if not self.kite:
                raise ValueError("KiteConnect not initialized")
                
            self.request_token = request_token
            
            # Generate access token
            data = self.kite.generate_session(
                request_token=request_token,
                api_secret=self.api_secret
            )
            
            self.access_token = data["access_token"]
            self.kite.set_access_token(self.access_token)
            
            # Verify authentication
            profile = self.kite.profile()
            self.logger.info(f"Authentication successful for user: {profile['user_name']}")
            
            # Load instruments
            self._load_instruments()
            
            return True
            
        except KiteException as e:
            self.logger.error(f"Authentication failed: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error during authentication: {e}")
            return False
    
    def _load_instruments(self):
        """Load and cache instrument tokens"""
        try:
            # Get NFO instruments (F&O)
            instruments = self.kite.instruments("NFO")
            
            for instrument in instruments:
                # Focus on NIFTY and BANKNIFTY
                if instrument['name'] in ['NIFTY', 'BANKNIFTY']:
                    key = f"{instrument['name']}_{instrument['expiry']}_{instrument['strike']}_{instrument['instrument_type']}"
                    self.instruments_map[key] = instrument
            
            self.logger.info(f"Loaded {len(self.instruments_map)} F&O instruments")
            
        except Exception as e:
            self.logger.error(f"Failed to load instruments: {e}")
    
    def get_instrument_token(self, contract: IndexContract) -> Optional[int]:
        """Get instrument token for a contract"""
        try:
            key = f"{contract.symbol}_{contract.expiry.strftime('%Y-%m-%d')}_{contract.strike}_{contract.instrument_type.value}"
            
            instrument = self.instruments_map.get(key)
            if instrument:
                return instrument['instrument_token']
            
            # Fallback: search through instruments
            for instrument in self.instruments_map.values():
                if (instrument['name'] == contract.symbol and 
                    instrument['expiry'] == contract.expiry.strftime('%Y-%m-%d') and
                    instrument['instrument_type'] == contract.instrument_type.value):
                    
                    if contract.strike is None or instrument['strike'] == contract.strike:
                        return instrument['instrument_token']
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting instrument token: {e}")
            return None
    
    async def place_order(self, contract: IndexContract, quantity: int, 
                         order_type: OrderType, price: Optional[float] = None,
                         stop_loss: Optional[float] = None,
                         target: Optional[float] = None) -> OrderResponse:
        """
        Place order with advanced order management
        """
        try:
            # Get instrument token
            instrument_token = self.get_instrument_token(contract)
            if not instrument_token:
                return OrderResponse("", OrderStatus.REJECTED, "Instrument not found", datetime.now())
            
            # Determine transaction type
            transaction_type = "BUY" if quantity > 0 else "SELL"
            quantity = abs(quantity)
            
            # Get trading symbol
            trading_symbol = self._get_trading_symbol(contract)
            
            # Prepare order parameters
            order_params = {
                "exchange": "NFO",
                "tradingsymbol": trading_symbol,
                "transaction_type": transaction_type,
                "quantity": quantity,
                "product": "MIS",  # Intraday
                "order_type": self._convert_order_type(order_type),
                "validity": "DAY"
            }
            
            # Add price for limit orders
            if order_type in [OrderType.LIMIT, OrderType.STOP_LOSS]:
                if price is None:
                    return OrderResponse("", OrderStatus.REJECTED, "Price required for limit/SL orders", datetime.now())
                order_params["price"] = price
            
            # Add trigger price for stop loss orders
            if order_type in [OrderType.STOP_LOSS, OrderType.STOP_LOSS_MARKET]:
                if stop_loss is None:
                    return OrderResponse("", OrderStatus.REJECTED, "Trigger price required for SL orders", datetime.now())
                order_params["trigger_price"] = stop_loss
            
            # Place main order
            order_id = self.kite.place_order(**order_params)
            
            # Track order
            self.pending_orders[order_id] = {
                "contract": contract,
                "params": order_params,
                "timestamp": datetime.now()
            }
            
            # Place bracket orders if stop loss and target provided
            if stop_loss and target and order_type == OrderType.MARKET:
                await self._place_bracket_order(order_id, stop_loss, target)
            
            self.logger.info(f"Order placed: {order_id} - {trading_symbol} {transaction_type} {quantity}")
            
            return OrderResponse(order_id, OrderStatus.PENDING, "Order placed successfully", datetime.now())
            
        except KiteException as e:
            self.logger.error(f"Kite API error placing order: {e}")
            return OrderResponse("", OrderStatus.REJECTED, str(e), datetime.now())
        except Exception as e:
            self.logger.error(f"Error placing order: {e}")
            return OrderResponse("", OrderStatus.REJECTED, str(e), datetime.now())
    
    def _get_trading_symbol(self, contract: IndexContract) -> str:
        """Generate trading symbol for Zerodha"""
        if contract.instrument_type == InstrumentType.INDEX_FUTURE:
            return f"{contract.symbol}{contract.expiry.strftime('%y%m%d')}FUT"
        else:
            strike_str = f"{int(contract.strike):05d}"
            option_suffix = "CE" if contract.option_type == OptionType.CALL else "PE"
            return f"{contract.symbol}{contract.expiry.strftime('%y%m%d')}{strike_str}{option_suffix}"
    
    def _convert_order_type(self, order_type: OrderType) -> str:
        """Convert internal order type to Kite order type"""
        mapping = {
            OrderType.MARKET: "MARKET",
            OrderType.LIMIT: "LIMIT",
            OrderType.STOP_LOSS: "SL",
            OrderType.STOP_LOSS_MARKET: "SL-M"
        }
        return mapping.get(order_type, "MARKET")
    
    async def _place_bracket_order(self, parent_order_id: str, stop_loss: float, target: float):
        """Place stop loss and target orders"""
        try:
            # Wait for parent order to execute
            await asyncio.sleep(1)
            
            # Check parent order status
            order_info = self.get_order_info(parent_order_id)
            if order_info and order_info.get('status') == 'COMPLETE':
                # Place stop loss and target orders
                # Implementation would depend on specific bracket order logic
                pass
                
        except Exception as e:
            self.logger.error(f"Error placing bracket orders: {e}")
    
    def get_order_info(self, order_id: str) -> Optional[Dict]:
        """Get order information"""
        try:
            orders = self.kite.orders()
            for order in orders:
                if order['order_id'] == order_id:
                    return order
            return None
        except Exception as e:
            self.logger.error(f"Error getting order info: {e}")
            return None
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel pending order"""
        try:
            self.kite.cancel_order(order_id=order_id)
            self.logger.info(f"Order cancelled: {order_id}")
            return True
        except Exception as e:
            self.logger.error(f"Error cancelling order {order_id}: {e}")
            return False
    
    def modify_order(self, order_id: str, quantity: Optional[int] = None, 
                    price: Optional[float] = None) -> bool:
        """Modify existing order"""
        try:
            modify_params = {}
            if quantity is not None:
                modify_params['quantity'] = quantity
            if price is not None:
                modify_params['price'] = price
            
            self.kite.modify_order(order_id=order_id, **modify_params)
            self.logger.info(f"Order modified: {order_id}")
            return True
        except Exception as e:
            self.logger.error(f"Error modifying order {order_id}: {e}")
            return False
    
    def get_positions(self) -> List[BrokerPosition]:
        """Get current positions from broker"""
        try:
            positions_data = self.kite.positions()
            
            positions = []
            for pos_data in positions_data['net']:
                if pos_data['quantity'] != 0:  # Only active positions
                    position = BrokerPosition(
                        tradingsymbol=pos_data['tradingsymbol'],
                        exchange=pos_data['exchange'],
                        quantity=pos_data['quantity'],
                        average_price=pos_data['average_price'],
                        last_price=pos_data['last_price'],
                        pnl=pos_data['pnl'],
                        product=pos_data['product'],
                        instrument_token=pos_data['instrument_token']
                    )
                    positions.append(position)
            
            return positions
            
        except Exception as e:
            self.logger.error(f"Error getting positions: {e}")
            return []
    
    def get_holdings(self) -> List[Dict]:
        """Get current holdings"""
        try:
            return self.kite.holdings()
        except Exception as e:
            self.logger.error(f"Error getting holdings: {e}")
            return []
    
    def get_margins(self) -> Dict[str, float]:
        """Get account margins"""
        try:
            margins = self.kite.margins()
            return {
                "available_cash": margins['equity']['available']['live_balance'],
                "used_margin": margins['equity']['used']['live_balance'],
                "total_margin": margins['equity']['available']['live_balance'] + margins['equity']['used']['live_balance']
            }
        except Exception as e:
            self.logger.error(f"Error getting margins: {e}")
            return {"available_cash": 0, "used_margin": 0, "total_margin": 0}
    
    def get_historical_data(self, instrument_token: int, from_date: datetime, 
                           to_date: datetime, interval: str = "minute") -> List[Dict]:
        """Get historical OHLCV data"""
        try:
            return self.kite.historical_data(
                instrument_token=instrument_token,
                from_date=from_date,
                to_date=to_date,
                interval=interval
            )
        except Exception as e:
            self.logger.error(f"Error getting historical data: {e}")
            return []
    
    def setup_websocket(self, on_tick_callback: Callable = None):
        """Setup WebSocket for real-time data"""
        try:
            if not self.access_token:
                raise ValueError("Access token required for WebSocket")
            
            self.ticker = KiteTicker(
                api_key=self.api_key,
                access_token=self.access_token
            )
            
            # Set up callbacks
            self.ticker.on_ticks = self._on_ticks if not on_tick_callback else on_tick_callback
            self.ticker.on_connect = self._on_connect
            self.ticker.on_close = self._on_close
            self.ticker.on_error = self._on_error
            self.ticker.on_order_update = self._on_order_update
            
            self.logger.info("WebSocket setup completed")
            
        except Exception as e:
            self.logger.error(f"Error setting up WebSocket: {e}")
    
    def subscribe_instruments(self, instrument_tokens: List[int]):
        """Subscribe to instruments for real-time data"""
        try:
            if self.ticker:
                self.ticker.subscribe(instrument_tokens)
                self.ticker.set_mode(self.ticker.MODE_FULL, instrument_tokens)
                self.subscribed_tokens.update(instrument_tokens)
                self.logger.info(f"Subscribed to {len(instrument_tokens)} instruments")
        except Exception as e:
            self.logger.error(f"Error subscribing to instruments: {e}")
    
    def unsubscribe_instruments(self, instrument_tokens: List[int]):
        """Unsubscribe from instruments"""
        try:
            if self.ticker:
                self.ticker.unsubscribe(instrument_tokens)
                self.subscribed_tokens.difference_update(instrument_tokens)
                self.logger.info(f"Unsubscribed from {len(instrument_tokens)} instruments")
        except Exception as e:
            self.logger.error(f"Error unsubscribing from instruments: {e}")
    
    def start_websocket(self):
        """Start WebSocket connection"""
        if self.ticker:
            self.ticker.connect(threaded=True)
    
    def stop_websocket(self):
        """Stop WebSocket connection"""
        if self.ticker:
            self.ticker.close()
    
    def _on_ticks(self, ws, ticks):
        """Handle incoming ticks"""
        self.logger.debug(f"Received {len(ticks)} ticks")
        # Process ticks here or pass to market data manager
    
    def _on_connect(self, ws, response):
        """WebSocket connection callback"""
        self.logger.info("WebSocket connected successfully")
    
    def _on_close(self, ws, code, reason):
        """WebSocket close callback"""
        self.logger.warning(f"WebSocket closed: {code} - {reason}")
    
    def _on_error(self, ws, code, reason):
        """WebSocket error callback"""
        self.logger.error(f"WebSocket error: {code} - {reason}")
    
    def _on_order_update(self, ws, data):
        """Handle order updates"""
        try:
            order_id = data.get('order_id')
            status = data.get('status')
            
            self.logger.info(f"Order update: {order_id} - {status}")
            
            # Notify callbacks
            for callback in self.order_callbacks:
                try:
                    callback(data)
                except Exception as e:
                    self.logger.error(f"Order callback error: {e}")
                    
        except Exception as e:
            self.logger.error(f"Error processing order update: {e}")
    
    def add_order_callback(self, callback: Callable):
        """Add callback for order updates"""
        self.order_callbacks.append(callback)
    
    def get_ltp(self, instrument_tokens: List[int]) -> Dict[int, float]:
        """Get Last Traded Price for instruments"""
        try:
            quotes = self.kite.ltp([f"NFO:{token}" for token in instrument_tokens])
            return {int(key.split(':')[1]): value['last_price'] for key, value in quotes.items()}
        except Exception as e:
            self.logger.error(f"Error getting LTP: {e}")
            return {}
    
    def get_quote(self, instrument_tokens: List[int]) -> Dict[int, Dict]:
        """Get detailed quotes for instruments"""
        try:
            quotes = self.kite.quote([f"NFO:{token}" for token in instrument_tokens])
            return {int(key.split(':')[1]): value for key, value in quotes.items()}
        except Exception as e:
            self.logger.error(f"Error getting quotes: {e}")
            return {}
    
    def calculate_margins_required(self, orders: List[Dict]) -> Dict[str, float]:
        """Calculate margins required for orders"""
        try:
            margin_data = self.kite.order_margins(orders)
            return {
                "total": margin_data.get('total', 0),
                "available": self.get_margins()['available_cash']
            }
        except Exception as e:
            self.logger.error(f"Error calculating margins: {e}")
            return {"total": 0, "available": 0}
    
    def is_market_open(self) -> bool:
        """Check if market is currently open"""
        try:
            # Simple market hours check (9:15 AM to 3:30 PM on weekdays)
            now = datetime.now()
            
            if now.weekday() >= 5:  # Weekend
                return False
            
            market_start = now.replace(hour=9, minute=15, second=0, microsecond=0)
            market_end = now.replace(hour=15, minute=30, second=0, microsecond=0)
            
            return market_start <= now <= market_end
            
        except Exception as e:
            self.logger.error(f"Error checking market hours: {e}")
            return False
    
    def cleanup(self):
        """Cleanup resources"""
        try:
            if self.ticker:
                self.ticker.close()
            self.logger.info("Zerodha integration cleanup completed")
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")


class OrderManager:
    """
    Advanced order management with execution algorithms
    """
    
    def __init__(self, zerodha: ZerodhaIntegration):
        self.zerodha = zerodha
        self.active_orders: Dict[str, Dict] = {}
        self.execution_queue: List[Dict] = []
        self.logger = logging.getLogger(__name__)
    
    async def execute_smart_order(self, contract: IndexContract, quantity: int, 
                                 max_slippage: float = 0.001) -> OrderResponse:
        """
        Execute order with smart order routing to minimize slippage
        """
        try:
            # Get current market depth
            instrument_token = self.zerodha.get_instrument_token(contract)
            if not instrument_token:
                return OrderResponse("", OrderStatus.REJECTED, "Instrument not found", datetime.now())
            
            quote = self.zerodha.get_quote([instrument_token]).get(instrument_token, {})
            
            if not quote:
                # Fallback to market order
                return await self.zerodha.place_order(contract, quantity, OrderType.MARKET)
            
            # Calculate optimal execution strategy
            bid_price = quote.get('depth', {}).get('buy', [{}])[0].get('price', 0)
            ask_price = quote.get('depth', {}).get('sell', [{}])[0].get('price', 0)
            last_price = quote.get('last_price', 0)
            
            if quantity > 0:  # Buy order
                target_price = bid_price if bid_price > 0 else last_price
                max_price = last_price * (1 + max_slippage)
                execution_price = min(target_price, max_price)
            else:  # Sell order
                target_price = ask_price if ask_price > 0 else last_price
                min_price = last_price * (1 - max_slippage)
                execution_price = max(target_price, min_price)
            
            # Place limit order with calculated price
            return await self.zerodha.place_order(contract, quantity, OrderType.LIMIT, execution_price)
            
        except Exception as e:
            self.logger.error(f"Error in smart order execution: {e}")
            return OrderResponse("", OrderStatus.REJECTED, str(e), datetime.now())
    
    async def execute_twap_order(self, contract: IndexContract, total_quantity: int, 
                                duration_minutes: int = 5) -> List[OrderResponse]:
        """
        Execute Time-Weighted Average Price (TWAP) order
        """
        try:
            responses = []
            slices = min(10, duration_minutes)  # Max 10 slices
            slice_quantity = total_quantity // slices
            remaining_quantity = total_quantity % slices
            
            slice_interval = (duration_minutes * 60) // slices  # seconds per slice
            
            for i in range(slices):
                quantity = slice_quantity + (1 if i < remaining_quantity else 0)
                
                if quantity != 0:
                    response = await self.execute_smart_order(contract, quantity)
                    responses.append(response)
                    
                    if i < slices - 1:  # Don't wait after last slice
                        await asyncio.sleep(slice_interval)
            
            return responses
            
        except Exception as e:
            self.logger.error(f"Error in TWAP execution: {e}")
            return []


# Configuration class for easy setup
@dataclass
class ZerodhaConfig:
    """Configuration for Zerodha integration"""
    api_key: str
    api_secret: str
    user_id: str
    auto_login: bool = False
    enable_websocket: bool = True
    log_level: str = "INFO"
