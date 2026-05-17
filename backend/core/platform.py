"""
NIFTY/BANKNIFTY Trading Platform
Core project structure and implementation plan focused on index F&O trading.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum
import datetime


class IndexType(Enum):
    NIFTY = "NIFTY"
    BANKNIFTY = "BANKNIFTY"


class InstrumentType(Enum):
    FUTURES = "FUT"
    CALL_OPTION = "CE"
    PUT_OPTION = "PE"


@dataclass
class IndexContract:
    """Core contract specification for NIFTY/BANKNIFTY F&O"""
    symbol: str
    index_type: IndexType
    instrument_type: InstrumentType
    strike_price: Optional[float] = None
    expiry_date: Optional[datetime.date] = None
    lot_size: int = 0
    tick_size: float = 0.05
    
    def __post_init__(self):
        if self.index_type == IndexType.NIFTY:
            self.lot_size = 25
        elif self.index_type == IndexType.BANKNIFTY:
            self.lot_size = 15


@dataclass
class MarketData:
    """Real-time market data for index F&O"""
    symbol: str
    ltp: float
    bid: float
    ask: float
    volume: int
    oi: int  # Open Interest
    timestamp: datetime.datetime
    
    # Option specific data
    iv: Optional[float] = None  # Implied Volatility
    delta: Optional[float] = None
    gamma: Optional[float] = None
    theta: Optional[float] = None
    vega: Optional[float] = None


@dataclass
class Position:
    """Trading position for index F&O"""
    symbol: str
    quantity: int  # +ve for long, -ve for short
    average_price: float
    current_price: float
    pnl: float
    margin_used: float
    
    @property
    def market_value(self) -> float:
        return self.quantity * self.current_price
    
    @property
    def unrealized_pnl(self) -> float:
        return (self.current_price - self.average_price) * self.quantity


class TradingPlatform:
    """Main platform class for NIFTY/BANKNIFTY index F&O trading"""
    
    def __init__(self):
        self.supported_indices = [IndexType.NIFTY, IndexType.BANKNIFTY]
        self.positions: Dict[str, Position] = {}
        self.market_data: Dict[str, MarketData] = {}
        self.is_market_open = False
        
    def get_atm_strike(self, index_type: IndexType, spot_price: float) -> float:
        """Get the at-the-money strike price for given index and spot price"""
        if index_type == IndexType.NIFTY:
            # Round to nearest 50
            return round(spot_price / 50) * 50
        elif index_type == IndexType.BANKNIFTY:
            # Round to nearest 100  
            return round(spot_price / 100) * 100
            
    def get_option_chain(self, index_type: IndexType, expiry: datetime.date, 
                        range_points: Optional[int] = None) -> List[IndexContract]:
        """Get option chain for given index and expiry"""
        if not range_points:
            range_points = 500 if index_type == IndexType.NIFTY else 1000
            
        # This would be implemented to fetch from Zerodha API
        # For now, return empty list
        return []
        
    def place_order(self, contract: IndexContract, quantity: int, 
                   order_type: str = "MARKET") -> str:
        """Place order for index F&O contract"""
        # This would integrate with Zerodha Kite API
        # Return order_id for tracking
        return "ORDER_123456"  # Placeholder order ID
        
    def get_portfolio_summary(self) -> Dict:
        """Get current portfolio summary for index F&O positions"""
        total_pnl = sum(pos.pnl for pos in self.positions.values())
        total_margin = sum(pos.margin_used for pos in self.positions.values())
        
        return {
            'total_positions': len(self.positions),
            'total_pnl': total_pnl,
            'total_margin_used': total_margin,
            'available_margin': self.get_available_margin(),
            'indices_traded': list(set(pos.symbol.split('_')[0] 
                                     for pos in self.positions.values()))
        }
        
    def get_available_margin(self) -> float:
        """Calculate available margin for new trades"""
        # This would integrate with Zerodha margin API
        return 100000.0  # Placeholder available margin


# Strategy Framework for Index F&O
class IndexStrategy:
    """Base strategy class for NIFTY/BANKNIFTY trading"""
    
    def __init__(self, name: str, indices: List[IndexType]):
        self.name = name
        self.indices = indices
        self.active = False
        
    def on_market_data(self, data: MarketData):
        """Called when new market data arrives"""
        pass
        
    def on_order_update(self, order_id: str, status: str):
        """Called when order status changes"""
        pass
        
    def should_enter_trade(self, index_type: IndexType) -> bool:
        """Check if strategy should enter new trade"""
        return False
        
    def should_exit_trade(self, position: Position) -> bool:
        """Check if strategy should exit existing position"""
        return False


# Example: Simple momentum strategy for index futures
class IndexMomentumStrategy(IndexStrategy):
    """Simple momentum strategy for NIFTY/BANKNIFTY futures"""
    
    def __init__(self):
        super().__init__("Index Momentum", [IndexType.NIFTY, IndexType.BANKNIFTY])
        self.lookback_period = 5  # minutes
        self.price_history = {}
        
    def on_market_data(self, data: MarketData):
        """Track price momentum and signal trades"""
        symbol = data.symbol
        
        if symbol not in self.price_history:
            self.price_history[symbol] = []
            
        self.price_history[symbol].append(data.ltp)
        
        # Keep only lookback period
        if len(self.price_history[symbol]) > self.lookback_period:
            self.price_history[symbol].pop(0)
            
        # Calculate momentum
        if len(self.price_history[symbol]) >= self.lookback_period:
            momentum = self._calculate_momentum(symbol)
            
            if momentum > 0.5:  # Bullish momentum
                # Signal to buy futures
                pass
            elif momentum < -0.5:  # Bearish momentum  
                # Signal to sell futures
                pass
                
    def _calculate_momentum(self, symbol: str) -> float:
        """Calculate price momentum (-1 to +1)"""
        prices = self.price_history[symbol]
        if len(prices) < 2:
            return 0
            
        recent_avg = sum(prices[-3:]) / 3
        older_avg = sum(prices[:3]) / 3
        
        return (recent_avg - older_avg) / older_avg
