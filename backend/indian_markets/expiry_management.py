"""
Indian F&O Expiry Management Module
Handles NIFTY/BANKNIFTY expiry cycles, theta decay acceleration, and NSE auto square-off
"""

import logging
from datetime import datetime, date, time, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum
import calendar

logger = logging.getLogger(__name__)

class IndianMarketSession(Enum):
    PRE_OPEN = "PRE_OPEN"          # 09:00 - 09:15 (High volatility)
    NORMAL = "NORMAL"              # 09:15 - 15:30 (Normal trading)
    AUTO_SQUAREOFF = "AUTO_SQUAREOFF"  # 15:20 - 15:30 (Force close intraday)
    CLOSED = "CLOSED"              # Market closed

class ExpiryType(Enum):
    WEEKLY = "WEEKLY"              # BANKNIFTY - Every Thursday
    MONTHLY = "MONTHLY"            # NIFTY - Last Thursday of month
    QUARTERLY = "QUARTERLY"        # Last Thursday of quarter

class IndianExpiryManager:
    """Manages Indian F&O expiry cycles and related risk controls"""
    
    def __init__(self):
        self.weekly_expiry_day = 3  # Thursday (0=Monday)
        self.auto_squareoff_time = time(15, 20)  # 3:20 PM NSE auto square-off
        self.market_close_time = time(15, 30)    # 3:30 PM market close
        self.pre_open_start = time(9, 0)         # 9:00 AM pre-open start
        self.normal_session_start = time(9, 15)  # 9:15 AM normal session
        
        # Holiday calendar (major NSE holidays 2025)
        self.nse_holidays_2025 = [
            "2025-01-26",  # Republic Day
            "2025-03-14",  # Holi
            "2025-04-14",  # Ram Navami
            "2025-04-18",  # Good Friday
            "2025-05-01",  # May Day
            "2025-08-15",  # Independence Day
            "2025-10-02",  # Gandhi Jayanti
            "2025-11-01",  # Diwali
            "2025-11-21",  # Guru Nanak Jayanti
            "2025-12-25",  # Christmas
        ]
    
    def get_current_market_session(self) -> IndianMarketSession:
        """Get current NSE market session"""
        current_time = datetime.now().time()
        current_date = datetime.now().date()
        
        # Check if market is closed (holiday or weekend)
        if self.is_market_holiday(current_date) or current_date.weekday() >= 5:  # Sat/Sun
            return IndianMarketSession.CLOSED
        
        # Determine session based on time
        if self.pre_open_start <= current_time < self.normal_session_start:
            return IndianMarketSession.PRE_OPEN
        elif self.normal_session_start <= current_time < self.auto_squareoff_time:
            return IndianMarketSession.NORMAL
        elif self.auto_squareoff_time <= current_time < self.market_close_time:
            return IndianMarketSession.AUTO_SQUAREOFF
        else:
            return IndianMarketSession.CLOSED
    
    def is_market_holiday(self, check_date: date) -> bool:
        """Check if given date is NSE holiday"""
        return check_date.strftime("%Y-%m-%d") in self.nse_holidays_2025
    
    def is_expiry_day(self, symbol: str, check_date: Optional[date] = None) -> bool:
        """Check if given date is expiry day for symbol"""
        if check_date is None:
            check_date = datetime.now().date()
        
        if symbol == "BANKNIFTY":
            # Weekly expiry every Thursday
            return check_date.weekday() == self.weekly_expiry_day
        elif symbol == "NIFTY":
            # Monthly expiry - last Thursday of month
            return self.is_last_thursday_of_month(check_date)
        
        return False
    
    def is_last_thursday_of_month(self, check_date: date) -> bool:
        """Check if date is last Thursday of the month"""
        if check_date.weekday() != self.weekly_expiry_day:  # Not Thursday
            return False
        
        # Check if this is the last Thursday
        next_thursday = check_date + timedelta(days=7)
        return next_thursday.month != check_date.month
    
    def get_next_expiry_date(self, symbol: str) -> date:
        """Get next expiry date for given symbol"""
        today = datetime.now().date()
        
        if symbol == "BANKNIFTY":
            # Next Thursday
            days_ahead = self.weekly_expiry_day - today.weekday()
            if days_ahead <= 0:  # Target day already happened this week
                days_ahead += 7
            return today + timedelta(days=days_ahead)
        
        elif symbol == "NIFTY":
            # Last Thursday of current or next month
            current_month_last_thursday = self.get_last_thursday_of_month(today.year, today.month)
            
            if today <= current_month_last_thursday:
                return current_month_last_thursday
            else:
                # Next month
                next_month = today.month + 1 if today.month < 12 else 1
                next_year = today.year if today.month < 12 else today.year + 1
                return self.get_last_thursday_of_month(next_year, next_month)
        
        return today
    
    def get_last_thursday_of_month(self, year: int, month: int) -> date:
        """Get last Thursday of given month"""
        # Get last day of month
        last_day = calendar.monthrange(year, month)[1]
        last_date = datetime(year, month, last_day).date()
        
        # Find last Thursday
        days_back = (last_date.weekday() - self.weekly_expiry_day) % 7
        return last_date - timedelta(days=days_back)
    
    def get_days_to_expiry(self, symbol: str) -> int:
        """Get number of days until next expiry"""
        next_expiry = self.get_next_expiry_date(symbol)
        today = datetime.now().date()
        return (next_expiry - today).days
    
    def is_expiry_week(self, symbol: str) -> bool:
        """Check if current week is expiry week"""
        days_to_expiry = self.get_days_to_expiry(symbol)
        return days_to_expiry <= 7

class ThetaDecayManager:
    """Manages theta decay risk with Indian expiry patterns"""
    
    def __init__(self):
        self.expiry_manager = IndianExpiryManager()
        
    def calculate_theta_multiplier(self, symbol: str, position_theta: float) -> float:
        """Calculate theta decay acceleration multiplier"""
        days_to_expiry = self.expiry_manager.get_days_to_expiry(symbol)
        
        if days_to_expiry == 0:  # Expiry day
            return 5.0  # Extreme acceleration
        elif days_to_expiry == 1:  # Day before expiry
            return 3.0  # High acceleration
        elif days_to_expiry <= 3:  # Expiry week
            return 2.0  # Moderate acceleration
        elif days_to_expiry <= 7:  # Week before expiry
            return 1.5  # Slight acceleration
        else:
            return 1.0  # Normal decay
    
    def calculate_accelerated_theta(self, symbol: str, position_theta: float) -> float:
        """Calculate accelerated theta for position"""
        multiplier = self.calculate_theta_multiplier(symbol, position_theta)
        return position_theta * multiplier
    
    def should_exit_theta_risk(self, symbol: str, position_theta: float, 
                              current_pnl: float) -> Tuple[bool, str]:
        """Determine if position should be exited due to theta risk"""
        days_to_expiry = self.expiry_manager.get_days_to_expiry(symbol)
        accelerated_theta = self.calculate_accelerated_theta(symbol, position_theta)
        session = self.expiry_manager.get_current_market_session()
        
        # Expiry day forced exit
        if days_to_expiry == 0:
            if session == IndianMarketSession.AUTO_SQUAREOFF:
                return True, "Expiry day auto square-off imminent"
            elif session == IndianMarketSession.NORMAL and datetime.now().time() > time(15, 0):
                return True, "Expiry day - exit before auto square-off"
        
        # High theta risk exit
        if abs(accelerated_theta) > 1000:  # ₹1000+ daily theta decay
            if current_pnl < 0:  # Losing position with high theta
                return True, f"High theta risk: ₹{abs(accelerated_theta):.0f}/day decay"
        
        # Expiry week risk management
        if days_to_expiry <= 3 and abs(accelerated_theta) > 500:
            if current_pnl < -2000:  # ₹2000+ loss with theta risk
                return True, "Expiry week theta + loss risk"
        
        return False, "Theta risk acceptable"

class NSESessionManager:
    """Manages NSE session-specific trading rules and risk controls"""
    
    def __init__(self):
        self.expiry_manager = IndianExpiryManager()
        self.circuit_breaker_limit = 0.05  # 5% for indices
        
    def can_place_new_position(self, is_intraday: bool = True) -> Tuple[bool, str]:
        """Check if new positions can be placed"""
        session = self.expiry_manager.get_current_market_session()
        
        if session == IndianMarketSession.CLOSED:
            return False, "Market is closed"
        
        if session == IndianMarketSession.PRE_OPEN:
            return False, "High volatility during pre-open session"
        
        if session == IndianMarketSession.AUTO_SQUAREOFF and is_intraday:
            return False, "Auto square-off period - no new intraday positions"
        
        if session == IndianMarketSession.NORMAL:
            # Check if too close to auto square-off for intraday
            if is_intraday and datetime.now().time() > time(15, 0):
                return False, "Too close to auto square-off time"
        
        return True, "Position allowed"
    
    def should_force_exit_intraday(self) -> Tuple[bool, str]:
        """Check if intraday positions should be force exited"""
        session = self.expiry_manager.get_current_market_session()
        current_time = datetime.now().time()
        
        if session == IndianMarketSession.AUTO_SQUAREOFF:
            return True, "NSE auto square-off period"
        
        if session == IndianMarketSession.NORMAL and current_time > time(15, 15):
            return True, "Approaching auto square-off - manual exit"
        
        return False, "No forced exit required"
    
    def handle_circuit_breaker(self, price_change_pct: float, symbol: str) -> Tuple[bool, str]:
        """Handle circuit breaker situations"""
        if abs(price_change_pct) >= self.circuit_breaker_limit:
            return True, f"Circuit breaker hit: {price_change_pct:.2%} move in {symbol}"
        
        # Warning zone (80% of circuit breaker)
        if abs(price_change_pct) >= (self.circuit_breaker_limit * 0.8):
            return False, f"Circuit breaker warning: {price_change_pct:.2%} move"
        
        return False, "Normal market conditions"
    
    def get_session_risk_multiplier(self) -> float:
        """Get position size multiplier based on market session"""
        session = self.expiry_manager.get_current_market_session()
        
        if session == IndianMarketSession.PRE_OPEN:
            return 0.5  # Half size during high volatility
        elif session == IndianMarketSession.AUTO_SQUAREOFF:
            return 0.0  # No new positions
        else:
            return 1.0  # Normal size

class IndianFnORiskManager:
    """Comprehensive Indian F&O risk management"""
    
    def __init__(self):
        self.expiry_manager = IndianExpiryManager()
        self.theta_manager = ThetaDecayManager()
        self.session_manager = NSESessionManager()
        self.logger = logging.getLogger(__name__)
    
    def validate_new_position(self, symbol: str, is_intraday: bool, 
                             has_options: bool) -> Tuple[bool, str]:
        """Comprehensive validation for new positions"""
        # Check market session
        can_place, session_reason = self.session_manager.can_place_new_position(is_intraday)
        if not can_place:
            return False, f"Session restriction: {session_reason}"
        
        # Check expiry day restrictions
        if self.expiry_manager.is_expiry_day(symbol):
            if has_options and datetime.now().time() > time(14, 0):
                return False, "Expiry day - no new options after 2:00 PM"
        
        # Check expiry week restrictions
        if self.expiry_manager.is_expiry_week(symbol) and has_options:
            session_multiplier = self.session_manager.get_session_risk_multiplier()
            if session_multiplier < 1.0:
                return False, f"Expiry week - reduced position sizing: {session_multiplier}"
        
        return True, "Position validation passed"
    
    def check_exit_conditions(self, symbol: str, position_theta: float, 
                             current_pnl: float, is_intraday: bool) -> Tuple[bool, str]:
        """Check if position should be exited"""
        # Check forced intraday exit
        if is_intraday:
            should_exit, reason = self.session_manager.should_force_exit_intraday()
            if should_exit:
                return True, f"Forced exit: {reason}"
        
        # Check theta decay risk
        theta_exit, theta_reason = self.theta_manager.should_exit_theta_risk(
            symbol, position_theta, current_pnl
        )
        if theta_exit:
            return True, f"Theta risk: {theta_reason}"
        
        return False, "No exit required"
    
    def get_position_size_adjustment(self, symbol: str, base_size: float) -> Tuple[float, str]:
        """Get position size adjustment for Indian market conditions"""
        adjustment_factor = 1.0
        reasons = []
        
        # Session-based adjustment
        session_multiplier = self.session_manager.get_session_risk_multiplier()
        adjustment_factor *= session_multiplier
        if session_multiplier < 1.0:
            reasons.append(f"Session risk: {session_multiplier}")
        
        # Expiry-based adjustment
        if self.expiry_manager.is_expiry_day(symbol):
            adjustment_factor *= 0.5  # Half size on expiry day
            reasons.append("Expiry day: 0.5x")
        elif self.expiry_manager.is_expiry_week(symbol):
            adjustment_factor *= 0.7  # Reduced size in expiry week
            reasons.append("Expiry week: 0.7x")
        
        # Theta risk adjustment
        days_to_expiry = self.expiry_manager.get_days_to_expiry(symbol)
        if days_to_expiry <= 3:
            adjustment_factor *= 0.8  # Further reduction for high theta risk
            reasons.append("High theta risk: 0.8x")
        
        adjusted_size = base_size * adjustment_factor
        reason_str = ", ".join(reasons) if reasons else "No adjustments"
        
        return adjusted_size, reason_str
    
    def log_risk_status(self, symbol: str):
        """Log current risk status for symbol"""
        days_to_expiry = self.expiry_manager.get_days_to_expiry(symbol)
        session = self.expiry_manager.get_current_market_session()
        next_expiry = self.expiry_manager.get_next_expiry_date(symbol)
        
        self.logger.info(f"Risk Status - {symbol}:")
        self.logger.info(f"  Session: {session.value}")
        self.logger.info(f"  Days to expiry: {days_to_expiry}")
        self.logger.info(f"  Next expiry: {next_expiry}")
        self.logger.info(f"  Expiry day: {self.expiry_manager.is_expiry_day(symbol)}")
        self.logger.info(f"  Expiry week: {self.expiry_manager.is_expiry_week(symbol)}")
