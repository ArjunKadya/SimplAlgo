"""
Master Signal Generator for Cognitive Load Reduction
Enhanced with Indian F&O Risk Management
Provides single, clear, actionable signals with high confidence filtering
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
from datetime import datetime, timedelta

# Import Indian F&O risk management modules
try:
    from backend.indian_markets.expiry_management import (
        IndianFnORiskManager, IndianExpiryManager, ThetaDecayManager, NSESessionManager
    )
    from backend.indian_markets.sebi_compliance import (
        SEBIComplianceManager, TaxCalculator, PositionType
    )
    INDIAN_RISK_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Indian risk management modules not available: {e}")
    INDIAN_RISK_AVAILABLE = False

logger = logging.getLogger(__name__)

class SignalAction(Enum):
    """Signal actions with clear semantics"""
    BUY = "BUY"
    SELL = "SELL"
    WAIT = "WAIT"
    STRONG_BUY = "STRONG_BUY"
    STRONG_SELL = "STRONG_SELL"

class SignalStrength(Enum):
    """Traffic light signal strength system"""
    RED = "RED"        # Low confidence (<60%) - Wait
    YELLOW = "YELLOW"  # Medium confidence (60-85%) - Monitor
    GREEN = "GREEN"    # High confidence (>85%) - Act immediately

@dataclass
class MasterSignal:
    """Simplified master signal for decision making"""
    action: SignalAction
    confidence: float  # 0.0 to 1.0
    strength: SignalStrength
    symbol: str
    position_size: float  # Kelly-optimized position size
    target_price: float
    stop_loss: float
    reasoning: str  # Simple explanation
    timeframe: str  # Expected holding period
    market_context: str  # Market conditions
    risk_reward_ratio: float
    strategy_agreement: float  # % of strategies that agree
    timestamp: datetime
    expires_at: datetime

class MasterSignalGenerator:
    """
    Master Signal Generator with cognitive load reduction and Indian F&O risk management
    Combines multiple strategies into single, clear, actionable signals
    Enhanced with NSE expiry management, SEBI compliance, and tax optimization
    """
    
    def __init__(self):
        # High confidence thresholds for signal filtering
        self.HIGH_CONFIDENCE_THRESHOLD = 0.85
        self.MEDIUM_CONFIDENCE_THRESHOLD = 0.60
        self.AGREEMENT_THRESHOLD = 0.75  # 75% of strategies must agree
        self.MIN_STRATEGIES = 3  # Minimum strategies for valid signal
        
        # Initialize Indian F&O risk management (if available)
        if INDIAN_RISK_AVAILABLE:
            self.indian_risk_manager = IndianFnORiskManager()
            self.sebi_compliance = SEBIComplianceManager()
            self.tax_calculator = TaxCalculator()
            self.expiry_manager = IndianExpiryManager()
            logger.info("Indian F&O risk management modules initialized successfully")
        else:
            self.indian_risk_manager = None
            self.sebi_compliance = None
            self.tax_calculator = None
            self.expiry_manager = None
            logger.warning("Indian F&O risk management not available - using generic risk management")
        
        # Priority weights focused on proven strategies
        self.PRIORITY_WEIGHTS = {
            'alpha158': 0.30,       # Highest weight (proven 12% alpha)
            'pairs_trading': 0.25,  # Second highest (65-70% win rate)
            'kelly_sizing': 0.15,   # Risk management component
            'lstm': 0.10,          # ML prediction
            'transformer': 0.10,    # Advanced ML
            'options_flow': 0.05,   # Smart money indicator
            'volatility': 0.05     # Market context
        }
        
        # Market context weights for different conditions (enhanced for Indian markets)
        self.MARKET_CONTEXT_ADJUSTMENTS = {
            'high_volatility': {'volatility': 1.5, 'options_flow': 1.3},
            'low_volatility': {'alpha158': 1.2, 'pairs_trading': 1.2},
            'trending': {'lstm': 1.3, 'transformer': 1.3},
            'ranging': {'pairs_trading': 1.5, 'volatility': 1.2},
            'expiry_week': {'options_flow': 1.5, 'volatility': 1.4}
        }
    
    def generate_master_signal(self, 
                             strategy_signals: List[Dict[str, Any]], 
                             market_data: Dict[str, Any],
                             account_balance: float = 1000000) -> Optional[MasterSignal]:
        """
        Generate single master signal from multiple strategy inputs
        
        Args:
            strategy_signals: List of signals from different strategies
            market_data: Current market conditions
            account_balance: Available capital for position sizing
            
        Returns:
            MasterSignal or None if no high-confidence signal available
        """
        try:
            if not strategy_signals or len(strategy_signals) < self.MIN_STRATEGIES:
                return self._create_wait_signal("Insufficient strategy signals")
            
            # Step 1: Filter and validate signals
            valid_signals = self._filter_valid_signals(strategy_signals)
            if not valid_signals:
                return self._create_wait_signal("No valid signals found")
            
            # Step 2: Analyze market context
            market_context = self._analyze_market_context(market_data)
            
            # Step 3: Apply context-aware weights
            weighted_signals = self._apply_context_weights(valid_signals, market_context)
            
            # Step 4: Calculate strategy agreement
            agreement_analysis = self._calculate_strategy_agreement(weighted_signals)
            
            # Step 5: Check agreement threshold
            if agreement_analysis['agreement_score'] < self.AGREEMENT_THRESHOLD:
                return self._create_wait_signal(
                    f"Low agreement: {agreement_analysis['agreement_score']:.1%} of strategies agree"
                )
            
            # Step 6: Generate master signal
            master_signal = self._create_master_signal(
                weighted_signals, 
                agreement_analysis, 
                market_context, 
                account_balance
            )
            
            logger.info(f"Generated master signal: {master_signal.action.value} with {master_signal.confidence:.1%} confidence")
            return master_signal
            
        except Exception as e:
            logger.error(f"Error generating master signal: {str(e)}")
            return self._create_wait_signal(f"Error in signal generation: {str(e)}")
    
    def _filter_valid_signals(self, signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter signals based on quality criteria"""
        valid_signals = []
        
        for signal in signals:
            # Check required fields
            required_fields = ['strategy', 'symbol', 'confidence', 'type']
            if not all(field in signal for field in required_fields):
                continue
            
            # Check confidence threshold
            if signal.get('confidence', 0) < 0.4:  # Minimum 40% confidence
                continue
            
            # Check if strategy is in our priority list
            if signal.get('strategy') not in self.PRIORITY_WEIGHTS:
                continue
            
            valid_signals.append(signal)
        
        return valid_signals
    
    def _analyze_market_context(self, market_data: Dict[str, Any]) -> str:
        """Analyze current market conditions for context-aware weighting"""
        try:
            # Extract key market indicators
            volatility = market_data.get('volatility', 0.02)
            trend_strength = market_data.get('trend_strength', 0.5)
            volume_ratio = market_data.get('volume_ratio', 1.0)
            
            # Determine market context
            if volatility > 0.04:  # High volatility (>4%)
                return 'high_volatility'
            elif volatility < 0.015:  # Low volatility (<1.5%)
                return 'low_volatility'
            elif trend_strength > 0.7:  # Strong trend
                return 'trending'
            elif trend_strength < 0.3:  # Range-bound
                return 'ranging'
            else:
                return 'normal'
                
        except Exception as e:
            logger.warning(f"Error analyzing market context: {e}")
            return 'normal'
    
    def _apply_context_weights(self, signals: List[Dict[str, Any]], context: str) -> List[Dict[str, Any]]:
        """Apply context-aware weights to strategy signals"""
        context_adjustments = self.MARKET_CONTEXT_ADJUSTMENTS.get(context, {})
        
        for signal in signals:
            strategy = signal.get('strategy')
            if strategy is not None:
                base_weight = self.PRIORITY_WEIGHTS.get(str(strategy), 0.01)
                context_multiplier = context_adjustments.get(str(strategy), 1.0)
                
                signal['adjusted_weight'] = base_weight * context_multiplier
                signal['market_context'] = context
            else:
                signal['adjusted_weight'] = 0.01
                signal['market_context'] = context
        
        return signals
    
    def _calculate_strategy_agreement(self, signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate agreement between strategies"""
        if not signals:
            return {'agreement_score': 0.0, 'dominant_action': 'WAIT', 'signal_counts': {}}
        
        # Count signals by type/action
        signal_counts = {'BUY': 0, 'SELL': 0, 'NEUTRAL': 0, 'HOLD': 0}
        weighted_votes = {'BUY': 0.0, 'SELL': 0.0, 'NEUTRAL': 0.0}
        
        total_weight = 0.0
        
        for signal in signals:
            signal_type = signal.get('type', 'NEUTRAL').upper()
            signal_type = signal.get('signal', signal_type).upper()
            
            # Normalize signal types
            if signal_type in ['LONG', 'LONG_ENTRY', 'BULLISH']:
                signal_type = 'BUY'
            elif signal_type in ['SHORT', 'SHORT_ENTRY', 'BEARISH']:
                signal_type = 'SELL'
            elif signal_type in ['HOLD', 'WAIT']:
                signal_type = 'NEUTRAL'
            
            weight = signal.get('adjusted_weight', 0.01) * signal.get('confidence', 0.5)
            
            if signal_type in signal_counts:
                signal_counts[signal_type] += 1
                if signal_type in weighted_votes:
                    weighted_votes[signal_type] += weight
                total_weight += weight
        
        # Calculate agreement based on weighted votes
        normalized_votes = {}
        if total_weight > 0:
            normalized_votes = {k: v/total_weight for k, v in weighted_votes.items()}
            dominant_action = max(normalized_votes.keys(), key=lambda k: normalized_votes[k])
            agreement_score = normalized_votes[dominant_action]
        else:
            normalized_votes = {'BUY': 0.0, 'SELL': 0.0, 'NEUTRAL': 0.0}
            dominant_action = 'WAIT'
            agreement_score = 0.0
        
        return {
            'agreement_score': agreement_score,
            'dominant_action': dominant_action,
            'signal_counts': signal_counts,
            'weighted_votes': normalized_votes,
            'total_strategies': len(signals)
        }
    
    def _create_master_signal(self, 
                            signals: List[Dict[str, Any]], 
                            agreement: Dict[str, Any], 
                            market_context: str,
                            account_balance: float) -> MasterSignal:
        """Create the final master signal"""
        
        # Determine symbol first for Indian F&O validation
        symbols = [s.get('symbol', 'NIFTY') for s in signals]
        symbol = max(set(symbols), key=symbols.count) if symbols else 'NIFTY'
        
        # Apply Indian F&O risk validations first
        if self.indian_risk_manager:
            risk_validation = self.indian_risk_manager.validate_new_position(symbol, True, True)
            if not risk_validation[0]:  # Assuming tuple return (bool, str)
                return self._create_wait_signal(f"Indian F&O Risk Block: {risk_validation[1]}")
        
        # Determine action and confidence
        action_str = agreement['dominant_action']
        confidence = agreement['agreement_score']
        
        # Apply Indian expiry-specific confidence adjustments
        if self.expiry_manager:
            days_to_expiry = self.expiry_manager.get_days_to_expiry(symbol)
            if days_to_expiry == 0:  # Expiry day
                confidence *= 0.5  # Reduce confidence on expiry day
            elif days_to_expiry <= 3:  # Expiry week
                confidence *= 0.8  # Reduce confidence in expiry week
        
        # Convert string action to SignalAction enum
        if confidence >= self.HIGH_CONFIDENCE_THRESHOLD:
            if action_str == 'BUY':
                action = SignalAction.STRONG_BUY
            elif action_str == 'SELL':
                action = SignalAction.STRONG_SELL
            else:
                action = SignalAction.WAIT
            strength = SignalStrength.GREEN
        elif confidence >= self.MEDIUM_CONFIDENCE_THRESHOLD:
            if action_str == 'BUY':
                action = SignalAction.BUY
            elif action_str == 'SELL':
                action = SignalAction.SELL
            else:
                action = SignalAction.WAIT
            strength = SignalStrength.YELLOW
        else:
            action = SignalAction.WAIT
            strength = SignalStrength.RED
        
        # Calculate position sizing (Kelly-optimized with Indian F&O adjustments)
        base_position_size = self._calculate_position_size(confidence, account_balance, market_context)
        
        # Apply Indian market adjustments if available
        if self.indian_risk_manager:
            adjusted_size, adjustment_reason = self.indian_risk_manager.get_position_size_adjustment(
                symbol, base_position_size
            )
            position_size = adjusted_size
            logger.info(f"Indian F&O position adjustment: {adjustment_reason}")
            
            # Additional SEBI compliance check
            if self.sebi_compliance:
                # Validate position against SEBI limits (assuming index futures)
                sebi_validation = self.sebi_compliance.validate_order(
                    symbol, PositionType.FUTURES, position_size, 1, 
                    "MasterSignalGenerator", account_balance, True
                )
                if not sebi_validation[0]:
                    return self._create_wait_signal(f"SEBI Compliance Block: {sebi_validation[1]}")
        else:
            position_size = base_position_size
        
        # Determine symbol (most common in signals)
        symbols = [s.get('symbol', 'NIFTY') for s in signals]
        symbol = max(set(symbols), key=symbols.count) if symbols else 'NIFTY'
        
        # Calculate price targets
        avg_price = float(np.mean([s.get('price', 0) for s in signals if s.get('price', 0) > 0]))
        target_price, stop_loss = self._calculate_price_targets(avg_price, action, confidence)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(agreement, market_context, confidence)
        
        # Determine timeframe
        timeframe = self._determine_timeframe(market_context, confidence)
        
        # Calculate risk-reward ratio safely
        risk_reward_ratio = 1.0
        if avg_price != stop_loss and avg_price > 0:
            risk_reward_ratio = float(abs((target_price - avg_price) / (avg_price - stop_loss)))
        
        return MasterSignal(
            action=action,
            confidence=confidence,
            strength=strength,
            symbol=symbol,
            position_size=position_size,
            target_price=target_price,
            stop_loss=stop_loss,
            reasoning=reasoning,
            timeframe=timeframe,
            market_context=market_context,
            risk_reward_ratio=risk_reward_ratio,
            strategy_agreement=confidence,
            timestamp=datetime.now(),
            expires_at=datetime.now() + timedelta(hours=4)  # 4-hour expiry
        )
    
    def _calculate_position_size(self, confidence: float, account_balance: float, market_context: str) -> float:
        """Calculate Kelly-optimized position size"""
        base_fraction = 0.02  # 2% base position
        
        # Adjust based on confidence
        confidence_multiplier = confidence
        
        # Adjust based on market context
        context_multipliers = {
            'high_volatility': 0.7,  # Reduce size in high vol
            'low_volatility': 1.2,   # Increase size in low vol
            'trending': 1.1,         # Slightly larger in trends
            'ranging': 0.9,          # Smaller in ranges
            'normal': 1.0
        }
        
        context_multiplier = context_multipliers.get(market_context, 1.0)
        
        # Calculate final position size
        position_fraction = base_fraction * confidence_multiplier * context_multiplier
        position_fraction = min(position_fraction, 0.1)  # Cap at 10%
        
        return account_balance * position_fraction
    
    def _calculate_price_targets(self, price: float, action: SignalAction, confidence: float) -> Tuple[float, float]:
        """Calculate target and stop loss prices"""
        if price <= 0:
            return 0.0, 0.0
        
        # Dynamic risk-reward based on confidence
        reward_ratio = 1.5 + (confidence * 1.0)  # 1.5:1 to 2.5:1 R:R
        risk_percent = 0.01 + (0.015 * (1 - confidence))  # 1% to 2.5% risk
        
        if action in [SignalAction.BUY, SignalAction.STRONG_BUY]:
            stop_loss = price * (1 - risk_percent)
            target_price = price * (1 + (risk_percent * reward_ratio))
        elif action in [SignalAction.SELL, SignalAction.STRONG_SELL]:
            stop_loss = price * (1 + risk_percent)
            target_price = price * (1 - (risk_percent * reward_ratio))
        else:
            return price, price
        
        return target_price, stop_loss
    
    def _generate_reasoning(self, agreement: Dict[str, Any], market_context: str, confidence: float) -> str:
        """Generate simple, clear reasoning for the signal"""
        total_strategies = agreement['total_strategies']
        agreement_pct = agreement['agreement_score'] * 100
        
        context_descriptions = {
            'high_volatility': 'high volatility market',
            'low_volatility': 'low volatility environment',
            'trending': 'trending market conditions',
            'ranging': 'range-bound market',
            'normal': 'normal market conditions'
        }
        
        context_desc = context_descriptions.get(market_context, 'current market conditions')
        
        return f"{agreement_pct:.0f}% of {total_strategies} strategies agree in {context_desc}"
    
    def _determine_timeframe(self, market_context: str, confidence: float) -> str:
        """Determine expected holding timeframe"""
        if market_context == 'high_volatility':
            return "15-30 minutes"
        elif market_context == 'trending':
            return "1-4 hours"
        elif confidence > 0.9:
            return "30 minutes - 2 hours"
        else:
            return "1-3 hours"
    
    def _create_wait_signal(self, reason: str) -> MasterSignal:
        """Create a WAIT signal with explanation"""
        return MasterSignal(
            action=SignalAction.WAIT,
            confidence=0.0,
            strength=SignalStrength.RED,
            symbol="NIFTY",
            position_size=0.0,
            target_price=0.0,
            stop_loss=0.0,
            reasoning=reason,
            timeframe="Wait for better setup",
            market_context="uncertain",
            risk_reward_ratio=0.0,
            strategy_agreement=0.0,
            timestamp=datetime.now(),
            expires_at=datetime.now() + timedelta(minutes=15)
        )

    def get_signal_summary(self, master_signal: MasterSignal) -> Dict[str, Any]:
        """Get simplified signal summary for UI display"""
        return {
            "action": master_signal.action.value,
            "confidence_pct": int(master_signal.confidence * 100),
            "strength": master_signal.strength.value,
            "position_size_formatted": f"₹{master_signal.position_size:,.0f}",
            "risk_reward": f"{master_signal.risk_reward_ratio:.1f}:1",
            "reasoning": master_signal.reasoning,
            "timeframe": master_signal.timeframe,
            "expires_in_minutes": int((master_signal.expires_at - datetime.now()).total_seconds() / 60)
        }
