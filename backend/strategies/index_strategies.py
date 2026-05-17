"""
Index-specific trading strategies for NIFTY and BANKNIFTY F&O

Implementations of common strategies adapted for Indian index F&O market:
- ATM Straddle/Strangle
- Iron Condor
- Simple momentum 
- Options buying on volatility spikes
"""

import logging
from typing import Dict, List, Optional, Tuple
import datetime
from enum import Enum

from backend.core.platform import IndexType, InstrumentType, IndexContract, MarketData, Position
from backend.config.index_specs import NIFTY_SPECS, BANKNIFTY_SPECS, LIQUIDITY_PROFILE


class SignalType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    EXIT = "EXIT"


class StrategySignal:
    def __init__(self, signal_type: SignalType, contract: IndexContract, 
                 quantity: int, reason: str, confidence: float = 0.5):
        self.signal_type = signal_type
        self.contract = contract
        self.quantity = quantity
        self.reason = reason
        self.confidence = confidence  # 0.0 to 1.0
        self.timestamp = datetime.datetime.now()


class IndexF0Strategy:
    """Base class for index F&O strategies"""
    
    def __init__(self, name: str, indices: List[IndexType]):
        self.name = name
        self.indices = indices
        self.active = False
        self.positions: Dict[str, Position] = {}
        self.market_data_cache: Dict[str, MarketData] = {}
        self.logger = logging.getLogger(f"strategy.{name}")
        
        # Strategy parameters
        self.max_positions = 5
        self.max_loss_per_trade = 5000.0
        self.profit_target_multiplier = 2.0
        
    def on_market_data(self, data: MarketData) -> List[StrategySignal]:
        """Process market data and generate trading signals"""
        self.market_data_cache[data.symbol] = data
        return []
        
    def on_position_update(self, position: Position):
        """Handle position updates"""
        self.positions[position.symbol] = position
        
    def should_exit_position(self, position: Position) -> bool:
        """Check if position should be exited based on risk management"""
        
        # Stop loss check
        if position.pnl <= -self.max_loss_per_trade:
            self.logger.info(f"Stop loss triggered for {position.symbol}: PnL {position.pnl}")
            return True
            
        # Profit target check
        profit_target = self.max_loss_per_trade * self.profit_target_multiplier
        if position.pnl >= profit_target:
            self.logger.info(f"Profit target reached for {position.symbol}: PnL {position.pnl}")
            return True
            
        return False
        
    def get_index_from_symbol(self, symbol: str) -> Optional[IndexType]:
        """Extract index type from symbol"""
        if "NIFTY" in symbol and "BANKNIFTY" not in symbol:
            return IndexType.NIFTY
        elif "BANKNIFTY" in symbol:
            return IndexType.BANKNIFTY
        return None
        
    def is_liquid_time(self, index_type: IndexType) -> bool:
        """Check if current time is in liquid trading hours"""
        now = datetime.datetime.now()
        current_time = now.strftime("%H:%M")
        
        liquid_times = LIQUIDITY_PROFILE[index_type.value]['best_time']
        
        # Simple check for demo - in production would parse time ranges
        return "09:30" <= current_time <= "15:15"


class ATMStraddleStrategy(IndexF0Strategy):
    """ATM Straddle strategy for index options"""
    
    def __init__(self, indices: List[IndexType]):
        super().__init__("ATM_Straddle", indices)
        
        # Strategy specific parameters
        self.min_iv_threshold = 12.0  # Minimum IV to sell straddle
        self.max_iv_threshold = 25.0  # Maximum IV to avoid selling
        self.days_to_expiry_range = (5, 15)  # Ideal DTE range
        self.profit_target_percent = 50.0  # Close at 50% profit
        
    def on_market_data(self, data: MarketData) -> List[StrategySignal]:
        """Generate straddle signals based on market data"""
        signals = []
        
        index_type = self.get_index_from_symbol(data.symbol)
        if not self.active or not index_type or not self.is_liquid_time(index_type):
            return signals
            
        if index_type not in self.indices:
            return signals
            
        # Check if this is an options contract
        if not any(x in data.symbol for x in ["CE", "PE"]):
            return signals
            
        # For straddle, we need ATM call and put data
        if self._should_enter_straddle(data):
            signals.extend(self._generate_straddle_entry_signals(data))
            
        return signals
        
    def _should_enter_straddle(self, data: MarketData) -> bool:
        """Check if conditions are right to enter ATM straddle"""
        
        # Check IV levels
        if not data.iv or data.iv < self.min_iv_threshold or data.iv > self.max_iv_threshold:
            return False
            
        # Check if we already have positions in this index
        index_type = self.get_index_from_symbol(data.symbol)
        existing_positions = [p for p in self.positions.values() 
                            if self.get_index_from_symbol(p.symbol) == index_type]
        
        if len(existing_positions) >= 2:  # Already have straddle
            return False
            
        # Check time to expiry (would need expiry date from symbol)
        # For demo, assume it's within range
        
        return True
        
    def _generate_straddle_entry_signals(self, data: MarketData) -> List[StrategySignal]:
        """Generate entry signals for ATM straddle"""
        signals = []
        
        index_type = self.get_index_from_symbol(data.symbol)
        
        # Determine lot size
        lot_size = 25 if index_type == IndexType.NIFTY else 15
        
        # For demo, create placeholder contracts
        # In production, would fetch actual ATM strikes
        
        if "CE" in data.symbol:
            # Sell ATM call
            call_contract = IndexContract(
                symbol=data.symbol,
                index_type=index_type,  # index_type is guaranteed to be not None here
                instrument_type=InstrumentType.CALL_OPTION
            )
            
            signals.append(StrategySignal(
                signal_type=SignalType.SELL,
                contract=call_contract,
                quantity=lot_size,
                reason=f"ATM Straddle: Sell call at IV {data.iv:.1f}%",
                confidence=0.7
            ))
            
        return signals


class IndexMomentumStrategy(IndexF0Strategy):
    """Simple momentum strategy for index futures"""
    
    def __init__(self, indices: List[IndexType]):
        super().__init__("Index_Momentum", indices)
        
        # Strategy parameters
        self.lookback_minutes = 15
        self.momentum_threshold = 0.3  # 0.3% move to trigger
        self.price_history: Dict[str, List[Tuple[datetime.datetime, float]]] = {}
        
    def on_market_data(self, data: MarketData) -> List[StrategySignal]:
        """Generate momentum signals"""
        signals = []
        
        if not self.active:
            return signals
            
        # Only trade futures for momentum
        if "FUT" not in data.symbol:
            return signals
            
        index_type = self.get_index_from_symbol(data.symbol)
        if not index_type or index_type not in self.indices:
            return signals
            
        # Update price history
        self._update_price_history(data.symbol, data.ltp)
        
        # Calculate momentum
        momentum = self._calculate_momentum(data.symbol)
        
        if momentum is None:
            return signals
            
        # Generate signals based on momentum
        if abs(momentum) >= self.momentum_threshold:
            signals.extend(self._generate_momentum_signals(data, momentum))
            
        return signals
        
    def _update_price_history(self, symbol: str, price: float):
        """Update price history for momentum calculation"""
        now = datetime.datetime.now()
        
        if symbol not in self.price_history:
            self.price_history[symbol] = []
            
        self.price_history[symbol].append((now, price))
        
        # Keep only last lookback_minutes of data
        cutoff_time = now - datetime.timedelta(minutes=self.lookback_minutes)
        self.price_history[symbol] = [
            (timestamp, price) for timestamp, price in self.price_history[symbol]
            if timestamp > cutoff_time
        ]
        
    def _calculate_momentum(self, symbol: str) -> Optional[float]:
        """Calculate price momentum as percentage change"""
        if symbol not in self.price_history or len(self.price_history[symbol]) < 2:
            return None
            
        prices = [price for _, price in self.price_history[symbol]]
        
        if len(prices) < 10:  # Need minimum data points
            return None
            
        # Simple momentum: (current - start) / start
        start_price = prices[0]
        current_price = prices[-1]
        
        return ((current_price - start_price) / start_price) * 100
        
    def _generate_momentum_signals(self, data: MarketData, momentum: float) -> List[StrategySignal]:
        """Generate signals based on momentum"""
        signals = []
        
        index_type = self.get_index_from_symbol(data.symbol)
        lot_size = 25 if index_type == IndexType.NIFTY else 15
        
        # Check if we already have position in this index
        existing_positions = [p for p in self.positions.values() 
                            if self.get_index_from_symbol(p.symbol) == index_type]
        
        if existing_positions:
            return signals  # Already have position
            
        contract = IndexContract(
            symbol=data.symbol,
            index_type=index_type,  # index_type is guaranteed to be not None here
            instrument_type=InstrumentType.FUTURES
        )
        
        if momentum > self.momentum_threshold:
            # Bullish momentum - buy futures
            signals.append(StrategySignal(
                signal_type=SignalType.BUY,
                contract=contract,
                quantity=lot_size,
                reason=f"Bullish momentum: {momentum:.2f}%",
                confidence=min(0.9, abs(momentum) / 1.0)
            ))
            
        elif momentum < -self.momentum_threshold:
            # Bearish momentum - sell futures
            signals.append(StrategySignal(
                signal_type=SignalType.SELL,
                contract=contract,
                quantity=lot_size,
                reason=f"Bearish momentum: {momentum:.2f}%",
                confidence=min(0.9, abs(momentum) / 1.0)
            ))
            
        return signals


class VolatilityBreakoutStrategy(IndexF0Strategy):
    """Options buying strategy on volatility spikes"""
    
    def __init__(self, indices: List[IndexType]):
        super().__init__("Vol_Breakout", indices)
        
        # Strategy parameters
        self.iv_spike_threshold = 3.0  # 3 point IV increase
        self.max_option_price = 100.0  # Don't buy options above this price
        self.volume_threshold_multiplier = 1.5  # Volume should be 1.5x average
        
        self.iv_history: Dict[str, List[float]] = {}
        
    def on_market_data(self, data: MarketData) -> List[StrategySignal]:
        """Generate signals on volatility spikes"""
        signals = []
        
        if not self.active or not data.iv:
            return signals
            
        # Only trade options
        if not any(x in data.symbol for x in ["CE", "PE"]):
            return signals
            
        index_type = self.get_index_from_symbol(data.symbol)
        if not index_type or index_type not in self.indices:
            return signals
            
        # Track IV history
        self._update_iv_history(data.symbol, data.iv)
        
        # Check for IV spike
        if self._detect_iv_spike(data.symbol, data.iv):
            signals.extend(self._generate_vol_breakout_signals(data))
            
        return signals
        
    def _update_iv_history(self, symbol: str, iv: float):
        """Update IV history for spike detection"""
        if symbol not in self.iv_history:
            self.iv_history[symbol] = []
            
        self.iv_history[symbol].append(iv)
        
        # Keep only last 20 data points
        if len(self.iv_history[symbol]) > 20:
            self.iv_history[symbol].pop(0)
            
    def _detect_iv_spike(self, symbol: str, current_iv: float) -> bool:
        """Detect significant IV spike"""
        if symbol not in self.iv_history or len(self.iv_history[symbol]) < 5:
            return False
            
        # Calculate average IV over last few periods
        recent_avg_iv = sum(self.iv_history[symbol][-5:]) / 5
        
        # Check if current IV is significantly higher
        iv_increase = current_iv - recent_avg_iv
        
        return iv_increase >= self.iv_spike_threshold
        
    def _generate_vol_breakout_signals(self, data: MarketData) -> List[StrategySignal]:
        """Generate option buying signals on vol spike"""
        signals = []
        
        # Don't buy expensive options
        if data.ltp > self.max_option_price:
            return signals
            
        index_type = self.get_index_from_symbol(data.symbol)
        lot_size = 25 if index_type == IndexType.NIFTY else 15
        
        # Check existing positions
        existing_positions = [p for p in self.positions.values() 
                            if self.get_index_from_symbol(p.symbol) == index_type]
        
        if len(existing_positions) >= 2:  # Limit positions
            return signals
            
        contract = IndexContract(
            symbol=data.symbol,
            index_type=index_type,  # index_type is guaranteed to be not None here
            instrument_type=InstrumentType.CALL_OPTION if "CE" in data.symbol else InstrumentType.PUT_OPTION
        )
        
        signals.append(StrategySignal(
            signal_type=SignalType.BUY,
            contract=contract,
            quantity=lot_size,
            reason=f"IV spike: {data.iv:.1f}% (buying options)",
            confidence=0.6
        ))
        
        return signals
