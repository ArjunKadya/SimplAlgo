"""
Core Quantitative Strategy Engine for NIFTY/BANKNIFTY F&O

Implements advanced quantitative strategies with ML integration,
risk management, and performance optimization.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import logging
from abc import ABC, abstractmethod

# Import our custom modules
from .market_data import MarketDataManager, IndexContract, MarketTick, OptionChain
from backend.quant.advanced_models import (
    Alpha158FactorLibrary, MachineLearningPredictor, 
    StatisticalArbitrageEngine, VolatilityForecastingEngine
)
from backend.services.signal_storage_service import signal_storage, StrategySignal
import uuid


class SignalType(Enum):
    """Trading signal types"""
    STRONG_BUY = 2
    BUY = 1
    HOLD = 0
    SELL = -1
    STRONG_SELL = -2


class PositionType(Enum):
    """Position types"""
    LONG = "LONG"
    SHORT = "SHORT"
    NEUTRAL = "NEUTRAL"


class OrderType(Enum):
    """Order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "SL"
    STOP_LOSS_MARKET = "SL-M"


@dataclass
class Signal:
    """Trading signal with metadata"""
    symbol: str
    signal_type: SignalType
    confidence: float  # 0.0 to 1.0
    price: float
    timestamp: datetime
    strategy_name: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_actionable(self) -> bool:
        """Check if signal is strong enough to act on"""
        return abs(self.signal_type.value) >= 1 and self.confidence >= 0.6


@dataclass
class Position:
    """Trading position"""
    contract: IndexContract
    quantity: int  # Positive for long, negative for short
    entry_price: float
    current_price: float
    entry_time: datetime
    stop_loss: Optional[float] = None
    target_price: Optional[float] = None
    
    @property
    def pnl(self) -> float:
        """Unrealized P&L"""
        if self.quantity > 0:  # Long position
            return (self.current_price - self.entry_price) * abs(self.quantity)
        else:  # Short position
            return (self.entry_price - self.current_price) * abs(self.quantity)
    
    @property
    def pnl_percent(self) -> float:
        """P&L as percentage"""
        return (self.pnl / (self.entry_price * abs(self.quantity))) * 100
    
    @property
    def position_type(self) -> PositionType:
        """Position direction"""
        if self.quantity > 0:
            return PositionType.LONG
        elif self.quantity < 0:
            return PositionType.SHORT
        else:
            return PositionType.NEUTRAL


@dataclass
class Trade:
    """Completed trade record"""
    contract: IndexContract
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    quantity: int
    pnl: float
    commission: float
    strategy_name: str
    
    @property
    def net_pnl(self) -> float:
        """Net P&L after commission"""
        return self.pnl - self.commission
    
    @property
    def holding_time(self) -> timedelta:
        """Time held in position"""
        return self.exit_time - self.entry_time


class RiskManager:
    """
    Advanced risk management for F&O trading
    """
    
    def __init__(self, max_portfolio_risk: float = 0.02, max_position_size: float = 0.1):
        self.max_portfolio_risk = max_portfolio_risk  # 2% max portfolio risk
        self.max_position_size = max_position_size    # 10% max position size
        self.daily_loss_limit = 0.05  # 5% daily loss limit
        self.daily_pnl = 0.0
        self.logger = logging.getLogger(__name__)
    
    def calculate_position_size(self, signal: Signal, portfolio_value: float, 
                              volatility: float) -> int:
        """
        Calculate optimal position size using Kelly Criterion and risk limits
        """
        try:
            # Kelly fraction calculation
            win_rate = signal.confidence
            avg_win_loss_ratio = 1.5  # Assume 1.5:1 reward:risk ratio
            
            kelly_fraction = (win_rate * avg_win_loss_ratio - (1 - win_rate)) / avg_win_loss_ratio
            kelly_fraction = max(0, min(kelly_fraction, 0.25))  # Cap at 25%
            
            # Apply volatility adjustment
            vol_adjustment = min(1.0, 0.15 / volatility) if volatility > 0 else 1.0
            
            # Calculate position size
            risk_per_trade = self.max_portfolio_risk * kelly_fraction * vol_adjustment
            position_value = portfolio_value * risk_per_trade
            
            # Convert to lot quantity
            lot_size = 50 if signal.symbol == "NIFTY" else 25  # BANKNIFTY
            max_lots = int(position_value / (signal.price * lot_size))
            
            # Apply position size limits
            max_allowed_lots = int((portfolio_value * self.max_position_size) / (signal.price * lot_size))
            
            return min(max_lots, max_allowed_lots)
            
        except Exception as e:
            self.logger.error(f"Error calculating position size: {e}")
            return 0
    
    def check_risk_limits(self, position: Position, portfolio_value: float) -> Dict[str, bool]:
        """Check all risk limits for a position"""
        checks = {
            "position_size_ok": abs(position.pnl) / portfolio_value <= self.max_position_size,
            "stop_loss_ok": True,  # Will implement stop loss logic
            "daily_limit_ok": self.daily_pnl / portfolio_value >= -self.daily_loss_limit,
            "concentration_ok": True  # Will implement concentration limits
        }
        
        return checks
    
    def should_exit_position(self, position: Position, current_volatility: float) -> bool:
        """Determine if position should be exited based on risk"""
        # Dynamic stop loss based on volatility
        if position.stop_loss:
            if position.position_type == PositionType.LONG:
                return position.current_price <= position.stop_loss
            else:
                return position.current_price >= position.stop_loss
        
        # Exit if loss exceeds 3x volatility
        vol_based_stop = position.entry_price * current_volatility * 3
        if position.pnl_percent < -vol_based_stop:
            return True
            
        return False


class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies
    """
    
    def __init__(self, name: str, market_data: MarketDataManager):
        self.name = name
        self.market_data = market_data
        self.positions: Dict[str, Position] = {}
        self.signals_history: List[Signal] = []
        self.logger = logging.getLogger(f"strategy.{name}")
        
        # Strategy parameters
        self.is_active = True
        self.min_confidence = 0.6
        self.max_positions = 5
    
    @abstractmethod
    async def generate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """Generate trading signals from market data"""
        pass
    
    @abstractmethod
    def calculate_entry_price(self, signal: Signal) -> float:
        """Calculate optimal entry price for signal"""
        pass
    
    @abstractmethod
    def calculate_stop_loss(self, signal: Signal, entry_price: float) -> float:
        """Calculate stop loss price"""
        pass
    
    @abstractmethod
    def calculate_target_price(self, signal: Signal, entry_price: float) -> float:
        """Calculate target price"""
        pass
    
    def update_signal_history(self, signal: Signal):
        """Update signal history and store in database"""
        self.signals_history.append(signal)
        # Keep only last 1000 signals
        if len(self.signals_history) > 1000:
            self.signals_history = self.signals_history[-1000:]
        
        # Store signal in database for persistence
        self._store_signal_to_database(signal)
    
    def _store_signal_to_database(self, signal: Signal):
        """Store signal to database for persistence"""
        try:
            signal_id = f"st_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}"
            
            strategy_signal = StrategySignal(
                id=signal_id,
                strategy_name=self.name,
                symbol=signal.symbol,
                signal_type=signal.signal_type.name,
                confidence=signal.confidence,
                price=signal.price,
                metadata=signal.metadata,
                is_actionable=signal.is_actionable,
                timestamp=signal.timestamp
            )
            
            success = signal_storage.store_strategy_signal(strategy_signal)
            if success:
                logging.info(f"Stored signal for {signal.symbol} from {self.name} strategy")
            else:
                logging.error(f"Failed to store signal for {signal.symbol}")
                
        except Exception as e:
            logging.error(f"Error storing signal to database: {e}")


class QuantMomentumStrategy(BaseStrategy):
    """
    Quantitative momentum strategy using Alpha158 factors and ML
    """
    
    def __init__(self, market_data: MarketDataManager, lookback_period: int = 20):
        super().__init__("QuantMomentum", market_data)
        self.lookback_period = lookback_period
        self.ml_predictor = MachineLearningPredictor()
        self.alpha_factors = Alpha158FactorLibrary()
        
        # Strategy specific parameters
        self.momentum_threshold = 0.02  # 2% momentum threshold
        self.volatility_filter = True
        self.max_volatility = 0.05  # 5% max volatility
    
    async def generate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """Generate momentum signals using Alpha158 factors"""
        try:
            if len(data) < self.lookback_period:
                return []
            
            signals = []
            
            # Calculate Alpha158 factors
            factors = self.alpha_factors.calculate_all_factors(data)
            
            # Calculate momentum indicators
            momentum_signals = self._calculate_momentum_signals(data, factors)
            
            # Generate ML predictions
            ml_predictions = await self._generate_ml_predictions(data, factors)
            
            # Combine signals
            for symbol in ["NIFTY", "BANKNIFTY"]:
                if symbol in momentum_signals and symbol in ml_predictions:
                    combined_signal = self._combine_signals(
                        momentum_signals[symbol], 
                        ml_predictions[symbol]
                    )
                    
                    if combined_signal.is_actionable:
                        signals.append(combined_signal)
            
            return signals
            
        except Exception as e:
            self.logger.error(f"Error generating momentum signals: {e}")
            return []
    
    def _calculate_momentum_signals(self, data: pd.DataFrame, factors: pd.DataFrame) -> Dict[str, Signal]:
        """Calculate momentum-based signals"""
        signals = {}
        
        try:
            current_price = data['close'].iloc[-1]
            timestamp = datetime.now()
            
            # Multi-timeframe momentum
            short_mom = factors['alpha011'].iloc[-1]  # 1-day momentum
            medium_mom = factors['alpha012'].iloc[-1]  # 5-day momentum
            long_mom = factors['alpha013'].iloc[-1]   # 10-day momentum
            
            # Volatility filter
            volatility = factors['alpha004'].iloc[-1]
            vol_filter_passed = not self.volatility_filter or volatility <= self.max_volatility
            
            # RSI filter
            rsi = factors['alpha031'].iloc[-1]
            
            # Generate signal
            momentum_score = (short_mom * 0.5 + medium_mom * 0.3 + long_mom * 0.2)
            
            if vol_filter_passed:
                if momentum_score > self.momentum_threshold and rsi < 70:
                    signal_type = SignalType.BUY
                    confidence = min(0.9, abs(momentum_score) * 10)
                elif momentum_score < -self.momentum_threshold and rsi > 30:
                    signal_type = SignalType.SELL
                    confidence = min(0.9, abs(momentum_score) * 10)
                else:
                    signal_type = SignalType.HOLD
                    confidence = 0.5
                
                signal = Signal(
                    symbol="NIFTY",  # Will be adapted for both indices
                    signal_type=signal_type,
                    confidence=confidence,
                    price=current_price,
                    timestamp=timestamp,
                    strategy_name=self.name,
                    metadata={
                        "momentum_score": momentum_score,
                        "volatility": volatility,
                        "rsi": rsi
                    }
                )
                
                signals["NIFTY"] = signal
            
        except Exception as e:
            self.logger.error(f"Error calculating momentum signals: {e}")
        
        return signals
    
    async def _generate_ml_predictions(self, data: pd.DataFrame, factors: pd.DataFrame) -> Dict[str, Signal]:
        """Generate ML-based predictions"""
        try:
            # Prepare features for ML model
            feature_columns = [col for col in factors.columns if not factors[col].isna().all()]
            features = factors[feature_columns].fillna(0).iloc[-1:].values
            
            # Get ML prediction
            prediction = await self.ml_predictor.predict_direction(features)
            
            signal = Signal(
                symbol="NIFTY",
                signal_type=SignalType(int(prediction.prediction)),
                confidence=prediction.confidence,
                price=data['close'].iloc[-1],
                timestamp=datetime.now(),
                strategy_name=f"{self.name}_ML",
                metadata={"ml_confidence": prediction.confidence}
            )
            
            return {"NIFTY": signal}
            
        except Exception as e:
            self.logger.error(f"Error generating ML predictions: {e}")
            return {}
    
    def _combine_signals(self, momentum_signal: Signal, ml_signal: Signal) -> Signal:
        """Combine momentum and ML signals"""
        # Weighted combination
        momentum_weight = 0.6
        ml_weight = 0.4
        
        combined_strength = (
            momentum_signal.signal_type.value * momentum_signal.confidence * momentum_weight +
            ml_signal.signal_type.value * ml_signal.confidence * ml_weight
        )
        
        # Determine final signal
        if combined_strength > 0.6:
            signal_type = SignalType.BUY if combined_strength > 0 else SignalType.SELL
        elif abs(combined_strength) > 1.2:
            signal_type = SignalType.STRONG_BUY if combined_strength > 0 else SignalType.STRONG_SELL
        else:
            signal_type = SignalType.HOLD
        
        combined_confidence = min(0.95, abs(combined_strength))
        
        return Signal(
            symbol=momentum_signal.symbol,
            signal_type=signal_type,
            confidence=combined_confidence,
            price=momentum_signal.price,
            timestamp=datetime.now(),
            strategy_name=self.name,
            metadata={
                "momentum_signal": momentum_signal.signal_type.value,
                "ml_signal": ml_signal.signal_type.value,
                "combined_strength": combined_strength
            }
        )
    
    def calculate_entry_price(self, signal: Signal) -> float:
        """Calculate optimal entry price with slippage consideration"""
        base_price = signal.price
        
        # Add conservative slippage
        slippage = 0.0005  # 0.05% slippage
        
        if signal.signal_type.value > 0:  # Buy signal
            return base_price * (1 + slippage)
        else:  # Sell signal
            return base_price * (1 - slippage)
    
    def calculate_stop_loss(self, signal: Signal, entry_price: float) -> float:
        """Calculate stop loss using ATR-based method"""
        # Use 2x ATR for stop loss
        atr_multiplier = 2.0
        
        # Estimate ATR as 1% of price (will be improved with real ATR)
        estimated_atr = entry_price * 0.01
        
        if signal.signal_type.value > 0:  # Long position
            return entry_price - (estimated_atr * atr_multiplier)
        else:  # Short position
            return entry_price + (estimated_atr * atr_multiplier)
    
    def calculate_target_price(self, signal: Signal, entry_price: float) -> float:
        """Calculate target price using risk-reward ratio"""
        stop_loss = self.calculate_stop_loss(signal, entry_price)
        risk = abs(entry_price - stop_loss)
        
        # Target 2:1 reward-to-risk ratio
        reward_ratio = 2.0
        
        if signal.signal_type.value > 0:  # Long position
            return entry_price + (risk * reward_ratio)
        else:  # Short position
            return entry_price - (risk * reward_ratio)


class PairsArbitrageStrategy(BaseStrategy):
    """
    Statistical arbitrage between NIFTY and BANKNIFTY
    """
    
    def __init__(self, market_data: MarketDataManager):
        super().__init__("PairsArbitrage", market_data)
        self.stat_arb_engine = StatisticalArbitrageEngine()
        self.lookback_period = 60  # 60-day lookback for cointegration
        
        # Strategy parameters
        self.entry_threshold = 2.0  # 2-sigma entry threshold
        self.exit_threshold = 0.5   # 0.5-sigma exit threshold
        self.max_holding_days = 5   # Maximum holding period
    
    async def generate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """Generate pairs arbitrage signals"""
        try:
            # This would need NIFTY and BANKNIFTY data
            # For now, return empty list
            return []
            
        except Exception as e:
            self.logger.error(f"Error generating pairs signals: {e}")
            return []
    
    def calculate_entry_price(self, signal: Signal) -> float:
        return signal.price
    
    def calculate_stop_loss(self, signal: Signal, entry_price: float) -> float:
        return entry_price * 0.98 if signal.signal_type.value > 0 else entry_price * 1.02
    
    def calculate_target_price(self, signal: Signal, entry_price: float) -> float:
        return entry_price * 1.04 if signal.signal_type.value > 0 else entry_price * 0.96


class QuantitativeStrategyEngine:
    """
    Main strategy orchestrator that manages multiple quantitative strategies
    """
    
    def __init__(self, market_data: MarketDataManager):
        self.market_data = market_data
        self.strategies: Dict[str, BaseStrategy] = {}
        self.risk_manager = RiskManager()
        self.active_positions: Dict[str, Position] = {}
        self.trade_history: List[Trade] = []
        self.portfolio_value = 1000000  # 10 Lakh starting capital
        self.logger = logging.getLogger(__name__)
        
        # Initialize strategies
        self._initialize_strategies()
    
    def _initialize_strategies(self):
        """Initialize all trading strategies"""
        self.strategies = {
            "momentum": QuantMomentumStrategy(self.market_data),
            "pairs": PairsArbitrageStrategy(self.market_data)
        }
        
        self.logger.info(f"Initialized {len(self.strategies)} strategies")
    
    async def run_strategy_cycle(self):
        """Run one complete strategy cycle"""
        try:
            # Get latest market data
            for symbol in ["NIFTY", "BANKNIFTY"]:
                historical_data = self.market_data.get_historical_data(symbol, "1minute", 30)
                
                if not historical_data.empty:
                    # Generate signals from all strategies
                    all_signals = []
                    for strategy in self.strategies.values():
                        if strategy.is_active:
                            signals = await strategy.generate_signals(historical_data)
                            all_signals.extend(signals)
                    
                    # Process signals
                    await self._process_signals(all_signals)
            
            # Update existing positions
            await self._update_positions()
            
            # Risk management check
            self._perform_risk_checks()
            
        except Exception as e:
            self.logger.error(f"Error in strategy cycle: {e}")
    
    async def _process_signals(self, signals: List[Signal]):
        """Process and potentially act on trading signals"""
        for signal in signals:
            try:
                if signal.is_actionable and len(self.active_positions) < 10:
                    # Calculate position size
                    volatility = signal.metadata.get("volatility", 0.02)
                    position_size = self.risk_manager.calculate_position_size(
                        signal, self.portfolio_value, volatility
                    )
                    
                    if position_size > 0:
                        # Create position (in real implementation, this would place orders)
                        await self._create_position(signal, position_size)
                        
            except Exception as e:
                self.logger.error(f"Error processing signal: {e}")
    
    async def _create_position(self, signal: Signal, quantity: int):
        """Create new trading position"""
        try:
            # Calculate entry parameters
            strategy = self.strategies.get(signal.strategy_name.split("_")[0])
            if not strategy:
                return
            
            entry_price = strategy.calculate_entry_price(signal)
            stop_loss = strategy.calculate_stop_loss(signal, entry_price)
            target_price = strategy.calculate_target_price(signal, entry_price)
            
            # Create contract
            contract = IndexContract(
                symbol=signal.symbol,
                instrument_type=InstrumentType.INDEX_FUTURE,
                expiry=datetime.now() + timedelta(days=30)  # Current month expiry
            )
            
            # Create position
            position = Position(
                contract=contract,
                quantity=quantity if signal.signal_type.value > 0 else -quantity,
                entry_price=entry_price,
                current_price=entry_price,
                entry_time=datetime.now(),
                stop_loss=stop_loss,
                target_price=target_price
            )
            
            position_id = f"{signal.symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            self.active_positions[position_id] = position
            
            self.logger.info(f"Created position: {position_id} - {signal.symbol} {quantity} @ {entry_price}")
            
        except Exception as e:
            self.logger.error(f"Error creating position: {e}")
    
    async def _update_positions(self):
        """Update all active positions with current market prices"""
        for position_id, position in self.active_positions.items():
            try:
                # Get current price
                current_price = self.market_data.get_current_price(position.contract.symbol)
                if current_price > 0:
                    position.current_price = current_price
                
                # Check exit conditions
                if self._should_exit_position(position):
                    await self._close_position(position_id, "Exit condition met")
                    
            except Exception as e:
                self.logger.error(f"Error updating position {position_id}: {e}")
    
    def _should_exit_position(self, position: Position) -> bool:
        """Determine if position should be exited"""
        # Stop loss hit
        if position.stop_loss:
            if position.position_type == PositionType.LONG and position.current_price <= position.stop_loss:
                return True
            elif position.position_type == PositionType.SHORT and position.current_price >= position.stop_loss:
                return True
        
        # Target hit
        if position.target_price:
            if position.position_type == PositionType.LONG and position.current_price >= position.target_price:
                return True
            elif position.position_type == PositionType.SHORT and position.current_price <= position.target_price:
                return True
        
        # Time-based exit (holding too long)
        holding_time = datetime.now() - position.entry_time
        if holding_time.days >= 5:  # Max 5 days
            return True
        
        return False
    
    async def _close_position(self, position_id: str, reason: str):
        """Close an active position"""
        try:
            position = self.active_positions.pop(position_id)
            
            # Create trade record
            trade = Trade(
                contract=position.contract,
                entry_time=position.entry_time,
                exit_time=datetime.now(),
                entry_price=position.entry_price,
                exit_price=position.current_price,
                quantity=position.quantity,
                pnl=position.pnl,
                commission=abs(position.quantity) * 20,  # Estimated commission
                strategy_name=f"Unknown"  # Would track strategy name
            )
            
            self.trade_history.append(trade)
            self.portfolio_value += trade.net_pnl
            
            self.logger.info(f"Closed position: {position_id} - P&L: {trade.net_pnl:.2f} - Reason: {reason}")
            
        except Exception as e:
            self.logger.error(f"Error closing position {position_id}: {e}")
    
    def _perform_risk_checks(self):
        """Perform portfolio-wide risk checks"""
        try:
            total_exposure = sum(abs(pos.entry_price * pos.quantity) for pos in self.active_positions.values())
            exposure_ratio = total_exposure / self.portfolio_value
            
            if exposure_ratio > 0.8:  # 80% max exposure
                self.logger.warning(f"High portfolio exposure: {exposure_ratio:.2%}")
            
            # Daily P&L check
            today_pnl = sum(trade.net_pnl for trade in self.trade_history 
                          if trade.exit_time.date() == datetime.now().date())
            
            daily_return = today_pnl / self.portfolio_value
            if daily_return < -0.05:  # -5% daily loss limit
                self.logger.critical(f"Daily loss limit breached: {daily_return:.2%}")
                # In real implementation, would halt trading
                
        except Exception as e:
            self.logger.error(f"Error in risk checks: {e}")
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get current portfolio summary"""
        total_pnl = sum(pos.pnl for pos in self.active_positions.values())
        total_positions = len(self.active_positions)
        
        return {
            "portfolio_value": self.portfolio_value,
            "active_positions": total_positions,
            "unrealized_pnl": total_pnl,
            "total_trades": len(self.trade_history),
            "strategies_active": len([s for s in self.strategies.values() if s.is_active])
        }
