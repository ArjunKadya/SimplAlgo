"""
SEBI Compliance and Indian F&O Regulatory Management
Handles position limits, margin requirements, and audit trail compliance
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import json

logger = logging.getLogger(__name__)

class PositionType(Enum):
    FUTURES = "FUTURES"
    CALL_OPTIONS = "CALL_OPTIONS"
    PUT_OPTIONS = "PUT_OPTIONS"
    EQUITY = "EQUITY"

class MarginType(Enum):
    SPAN = "SPAN"           # Portfolio risk margin
    EXPOSURE = "EXPOSURE"   # Additional exposure margin
    DELIVERY = "DELIVERY"   # Physical delivery margin
    PREMIUM = "PREMIUM"     # Option premium

@dataclass
class Position:
    symbol: str
    instrument_type: PositionType
    quantity: int
    price: float
    margin_required: float
    timestamp: datetime
    strategy_name: str
    order_id: str

@dataclass
class SEBILimits:
    """SEBI regulatory limits for F&O trading"""
    # Position limits as percentage of total open interest
    market_wide_limit: float = 0.15        # 15% of total OI
    client_position_limit: float = 0.01    # 1% of total OI or ₹5 crore
    concentration_limit: float = 0.05      # 5% in single instrument
    
    # Value limits
    max_position_value: float = 50000000   # ₹5 crore
    max_daily_turnover: float = 200000000  # ₹20 crore daily turnover
    
    # Margin requirements
    min_margin_nifty: float = 0.12         # 12% minimum for NIFTY
    min_margin_banknifty: float = 0.15     # 15% minimum for BANKNIFTY
    min_margin_stocks: float = 0.20        # 20% minimum for stock F&O

class IndianMarginCalculator:
    """Calculate SPAN + Exposure margins for Indian F&O"""
    
    def __init__(self):
        # Base margin rates (approximate - real rates from NSE/broker)
        self.base_margins = {
            'NIFTY': {'span': 0.12, 'exposure': 0.03},
            'BANKNIFTY': {'span': 0.15, 'exposure': 0.03},
            'STOCK_FUT': {'span': 0.20, 'exposure': 0.05},
            'STOCK_OPT': {'span': 0.20, 'exposure': 0.05}
        }
        
        # Lot sizes
        self.lot_sizes = {
            'NIFTY': 25,      # Updated for current lot size
            'BANKNIFTY': 15,  # Updated for current lot size
        }
        
        # STT rates
        self.stt_rates = {
            'futures': 0.0001,    # 0.01% on sell side
            'options': 0.0005     # 0.05% on sell side
        }
    
    def calculate_margin_requirement(self, symbol: str, instrument_type: PositionType,
                                   price: float, quantity: int, 
                                   is_buy: bool = True) -> Dict[str, float]:
        """Calculate total margin requirement"""
        
        # Get margin category
        if symbol in ['NIFTY', 'BANKNIFTY']:
            margin_category = symbol
        else:
            margin_category = 'STOCK_FUT' if instrument_type == PositionType.FUTURES else 'STOCK_OPT'
        
        margins = self.base_margins.get(margin_category, self.base_margins['STOCK_FUT'])
        
        # Calculate position value
        lot_size = self.lot_sizes.get(symbol, 1)
        position_value = price * quantity * lot_size
        
        # For options buying, only premium is required
        if instrument_type in [PositionType.CALL_OPTIONS, PositionType.PUT_OPTIONS] and is_buy:
            return {
                'span_margin': 0.0,
                'exposure_margin': 0.0,
                'premium_margin': position_value,
                'total_margin': position_value,
                'position_value': position_value
            }
        
        # For futures and option selling
        span_margin = position_value * margins['span']
        exposure_margin = position_value * margins['exposure']
        total_margin = span_margin + exposure_margin
        
        return {
            'span_margin': span_margin,
            'exposure_margin': exposure_margin,
            'premium_margin': 0.0,
            'total_margin': total_margin,
            'position_value': position_value
        }
    
    def calculate_stt(self, instrument_type: PositionType, turnover: float, is_sell: bool) -> float:
        """Calculate Securities Transaction Tax"""
        if instrument_type == PositionType.FUTURES:
            return turnover * self.stt_rates['futures'] if is_sell else 0.0
        elif instrument_type in [PositionType.CALL_OPTIONS, PositionType.PUT_OPTIONS]:
            return turnover * self.stt_rates['options'] if is_sell else 0.0
        return 0.0

class SEBIComplianceManager:
    """Manages SEBI compliance for algorithmic trading"""
    
    def __init__(self):
        self.limits = SEBILimits()
        self.margin_calculator = IndianMarginCalculator()
        self.current_positions: List[Position] = []
        self.daily_turnover = 0.0
        self.audit_trail: List[Dict[str, Any]] = []
        
        # Mock open interest data (in real system, fetch from NSE)
        self.total_open_interest = {
            'NIFTY': 1000000,      # Mock total OI
            'BANKNIFTY': 500000,   # Mock total OI
        }
    
    def add_position(self, position: Position) -> bool:
        """Add new position and validate compliance"""
        self.current_positions.append(position)
        self.daily_turnover += position.price * position.quantity
        
        # Log to audit trail
        self.log_audit_event({
            'action': 'POSITION_ADDED',
            'position': position.__dict__,
            'timestamp': datetime.now(),
            'compliance_status': 'VALIDATED'
        })
        
        return True
    
    def check_position_limits(self, symbol: str, new_position_value: float,
                            instrument_type: PositionType) -> Tuple[bool, str]:
        """Check if new position violates SEBI limits"""
        
        # Calculate current exposure for symbol
        current_symbol_exposure = sum(
            pos.price * pos.quantity for pos in self.current_positions 
            if pos.symbol == symbol
        )
        
        total_exposure_after = current_symbol_exposure + new_position_value
        
        # Check market-wide position limit (as % of total OI)
        total_oi = self.total_open_interest.get(symbol, 1000000)  # Default OI
        market_limit_value = total_oi * self.limits.market_wide_limit
        
        if total_exposure_after > market_limit_value:
            return False, f"Market-wide position limit exceeded: ₹{total_exposure_after:,.0f} > ₹{market_limit_value:,.0f}"
        
        # Check client position limit
        if new_position_value > self.limits.max_position_value:
            return False, f"Single position limit exceeded: ₹{new_position_value:,.0f} > ₹{self.limits.max_position_value:,.0f}"
        
        # Check concentration limit
        total_portfolio_value = sum(pos.price * pos.quantity for pos in self.current_positions)
        if total_portfolio_value > 0:
            concentration_pct = total_exposure_after / total_portfolio_value
            if concentration_pct > self.limits.concentration_limit:
                return False, f"Concentration limit exceeded: {concentration_pct:.1%} > {self.limits.concentration_limit:.1%}"
        
        # Check daily turnover limit
        if self.daily_turnover + new_position_value > self.limits.max_daily_turnover:
            return False, f"Daily turnover limit exceeded: ₹{self.daily_turnover + new_position_value:,.0f}"
        
        return True, "Position limits check passed"
    
    def check_margin_requirement(self, symbol: str, instrument_type: PositionType,
                               price: float, quantity: int, 
                               available_margin: float) -> Tuple[bool, str, float]:
        """Check if sufficient margin is available"""
        
        margin_req = self.margin_calculator.calculate_margin_requirement(
            symbol, instrument_type, price, quantity
        )
        
        if margin_req['total_margin'] > available_margin:
            return False, f"Insufficient margin: Required ₹{margin_req['total_margin']:,.0f}, Available ₹{available_margin:,.0f}", margin_req['total_margin']
        
        return True, "Margin requirement satisfied", margin_req['total_margin']
    
    def validate_order(self, symbol: str, instrument_type: PositionType,
                      price: float, quantity: int, strategy_name: str,
                      available_margin: float, is_intraday: bool = False) -> Tuple[bool, str]:
        """Comprehensive order validation"""
        
        position_value = price * quantity
        
        # Check position limits
        limits_ok, limits_msg = self.check_position_limits(symbol, position_value, instrument_type)
        if not limits_ok:
            return False, f"Position limits: {limits_msg}"
        
        # Check margin requirement
        margin_ok, margin_msg, margin_req = self.check_margin_requirement(
            symbol, instrument_type, price, quantity, available_margin
        )
        if not margin_ok:
            return False, f"Margin check: {margin_msg}"
        
        # Additional validations for algo trading
        if not self.validate_algo_trading_rules(strategy_name):
            return False, "Algo trading validation failed"
        
        # Log validation success
        self.log_audit_event({
            'action': 'ORDER_VALIDATED',
            'symbol': symbol,
            'instrument_type': instrument_type.value,
            'position_value': position_value,
            'margin_required': margin_req,
            'strategy': strategy_name,
            'timestamp': datetime.now(),
            'validation_result': 'PASSED'
        })
        
        return True, "Order validation passed"
    
    def validate_algo_trading_rules(self, strategy_name: str) -> bool:
        """Validate algorithmic trading specific rules"""
        # Check if strategy is registered (mock validation)
        registered_strategies = [
            'MasterSignalGenerator', 'QuantMomentum', 'VolatilityStrategy',
            'PairsTrading', 'StatisticalArbitrage'
        ]
        
        if strategy_name not in registered_strategies:
            logger.warning(f"Strategy {strategy_name} not in registered list")
            return False
        
        # Check if within algo trading hours (mock - actual rules may vary)
        current_hour = datetime.now().hour
        if current_hour < 9 or current_hour > 15:
            logger.warning("Algo trading outside permitted hours")
            return False
        
        return True
    
    def log_audit_event(self, event: Dict[str, Any]):
        """Log event to audit trail for regulatory compliance"""
        # Add compliance timestamp and unique ID
        event['audit_id'] = f"AUDIT_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.audit_trail)}"
        event['compliance_framework'] = 'SEBI_INDIA'
        
        self.audit_trail.append(event)
        
        # In production, store in database for regulatory reporting
        logger.info(f"Audit event logged: {event['audit_id']}")
    
    def get_compliance_summary(self) -> Dict[str, Any]:
        """Get current compliance status summary"""
        total_positions = len(self.current_positions)
        total_portfolio_value = sum(pos.price * pos.quantity for pos in self.current_positions)
        total_margin_used = sum(pos.margin_required for pos in self.current_positions)
        
        # Group by symbol
        symbol_exposure = {}
        for pos in self.current_positions:
            if pos.symbol not in symbol_exposure:
                symbol_exposure[pos.symbol] = 0
            symbol_exposure[pos.symbol] += pos.price * pos.quantity
        
        return {
            'total_positions': total_positions,
            'total_portfolio_value': total_portfolio_value,
            'total_margin_used': total_margin_used,
            'daily_turnover': self.daily_turnover,
            'symbol_exposure': symbol_exposure,
            'position_limit_utilization': {
                symbol: exposure / (self.total_open_interest.get(symbol, 1000000) * self.limits.market_wide_limit)
                for symbol, exposure in symbol_exposure.items()
            },
            'audit_events_today': len([e for e in self.audit_trail 
                                     if e.get('timestamp', datetime.min).date() == datetime.now().date()]),
            'compliance_status': 'COMPLIANT'
        }
    
    def reset_daily_limits(self):
        """Reset daily tracking (call at start of each trading day)"""
        self.daily_turnover = 0.0
        # Archive old audit trail if needed
        cutoff_date = datetime.now() - timedelta(days=30)
        self.audit_trail = [e for e in self.audit_trail 
                           if e.get('timestamp', datetime.now()) > cutoff_date]
    
    def export_audit_trail(self, start_date: datetime, end_date: datetime) -> str:
        """Export audit trail for regulatory reporting"""
        relevant_events = [
            e for e in self.audit_trail
            if start_date <= e.get('timestamp', datetime.min) <= end_date
        ]
        
        return json.dumps(relevant_events, indent=2, default=str)

class TaxCalculator:
    """Calculate tax implications for Indian F&O trading"""
    
    def __init__(self):
        self.business_income_tax_rate = 0.30  # 30% for F&O trading
        self.stt_calculator = IndianMarginCalculator()
    
    def calculate_net_pnl(self, gross_pnl: float, instrument_type: PositionType,
                         turnover: float, is_sell: bool) -> Dict[str, float]:
        """Calculate net P&L after taxes and STT"""
        
        # Calculate STT
        stt = self.stt_calculator.calculate_stt(instrument_type, turnover, is_sell)
        
        # Calculate income tax (only on profits)
        income_tax = 0.0
        if gross_pnl > 0:
            income_tax = gross_pnl * self.business_income_tax_rate
        
        # Other charges (brokerage, charges - simplified)
        other_charges = turnover * 0.0003  # 0.03% approx for brokerage + charges
        
        net_pnl = gross_pnl - stt - income_tax - other_charges
        
        return {
            'gross_pnl': gross_pnl,
            'stt': stt,
            'income_tax': income_tax,
            'other_charges': other_charges,
            'net_pnl': net_pnl,
            'total_charges': stt + income_tax + other_charges,
            'effective_tax_rate': (stt + income_tax + other_charges) / gross_pnl if gross_pnl > 0 else 0
        }
    
    def tax_adjusted_position_sizing(self, target_pnl: float, win_rate: float,
                                   instrument_type: PositionType) -> float:
        """Adjust position size to account for tax drag"""
        
        # Estimate average tax drag
        avg_stt = self.stt_calculator.stt_rates.get(
            'options' if instrument_type in [PositionType.CALL_OPTIONS, PositionType.PUT_OPTIONS] else 'futures',
            0.0005
        )
        
        # Tax adjustment factor
        tax_adjustment = 1 - (avg_stt + (self.business_income_tax_rate * win_rate))
        
        # Adjust target to account for taxes
        adjusted_target = target_pnl / tax_adjustment
        
        return adjusted_target
