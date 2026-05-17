"""
Kelly Criterion Position Sizing Module
Implements Kelly Criterion for optimal position sizing based on win rate and win/loss ratio
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class KellyPositionSizer:
    """Implements Kelly Criterion for position sizing"""
    
    def __init__(self, lookback_period: int = 100, min_trades: int = 20, max_kelly: float = 0.25):
        self.lookback_period = lookback_period
        self.min_trades = min_trades
        self.max_kelly = max_kelly
        self.trade_history = []
        
    def calculate_kelly_fraction(self, win_rate: float, avg_win: float, avg_loss: float) -> float:
        """
        Calculate Kelly fraction: f = (bp - q) / b
        where:
        b = ratio of win amount to loss amount
        p = probability of winning
        q = probability of losing (1-p)
        """
        if avg_loss == 0 or win_rate == 0 or win_rate == 1:
            return 0.0
            
        b = avg_win / abs(avg_loss)  # Win/loss ratio
        p = win_rate
        q = 1 - p
        
        kelly_fraction = (b * p - q) / b
        
        # Cap at max_kelly to avoid over-leveraging
        return min(max(kelly_fraction, 0), self.max_kelly)
    
    def calculate_fractional_kelly(self, kelly_fraction: float, fraction: float = 0.25) -> float:
        """Apply fractional Kelly to reduce volatility"""
        return kelly_fraction * fraction
    
    def analyze_trade_history(self, trades: List[float]) -> Dict[str, Any]:
        """Analyze historical trades to calculate Kelly parameters"""
        if len(trades) < self.min_trades:
            return {
                'kelly_fraction': 0.0, 
                'win_rate': 0.0, 
                'avg_win': 0.0, 
                'avg_loss': 0.0,
                'total_trades': len(trades),
                'sharpe_ratio': 0.0
            }
        
        wins = [t for t in trades if t > 0]
        losses = [t for t in trades if t < 0]
        
        win_rate = float(len(wins) / len(trades)) if trades else 0.0
        avg_win = float(np.mean(wins)) if wins else 0.0
        avg_loss = float(np.mean(losses)) if losses else 0.0
        
        kelly_fraction = self.calculate_kelly_fraction(win_rate, avg_win, avg_loss)
        
        # Calculate Sharpe ratio
        returns_array = np.array(trades)
        sharpe_ratio = float(np.mean(returns_array) / np.std(returns_array)) if np.std(returns_array) > 0 else 0.0
        
        return {
            'kelly_fraction': kelly_fraction,
            'fractional_kelly': self.calculate_fractional_kelly(kelly_fraction),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'total_trades': len(trades),
            'sharpe_ratio': sharpe_ratio,
            'profit_factor': float(abs(avg_win * len(wins) / (avg_loss * len(losses)))) if losses else float('inf')
        }
    
    def get_position_size(self, signal_strength: float, account_balance: float, 
                         trade_history: Optional[List[float]] = None, 
                         use_fractional: bool = True) -> Dict[str, Any]:
        """Calculate optimal position size using Kelly Criterion"""
        if trade_history is None:
            trade_history = self.trade_history
            
        analysis = self.analyze_trade_history(trade_history)
        
        # Choose full or fractional Kelly
        kelly_fraction = analysis['fractional_kelly'] if use_fractional else analysis['kelly_fraction']
        
        # Adjust for signal strength
        adjusted_fraction = kelly_fraction * signal_strength
        
        # Calculate position size
        position_size = account_balance * adjusted_fraction
        
        return {
            'position_size': position_size,
            'kelly_fraction': kelly_fraction,
            'signal_strength': signal_strength,
            'adjusted_fraction': adjusted_fraction,
            'analysis': analysis
        }
    
    def add_trade_result(self, trade_return: float):
        """Add a completed trade to history"""
        self.trade_history.append(trade_return)
        logger.info(f"Added trade result: {trade_return:.4f}")
        
        # Keep only recent trades
        if len(self.trade_history) > self.lookback_period:
            self.trade_history = self.trade_history[-self.lookback_period:]
    
    def generate_signals(self, current_positions: Dict[str, float], 
                        account_balance: float) -> List[Dict[str, Any]]:
        """Generate position sizing signals for current positions"""
        signals = []
        
        if len(self.trade_history) < self.min_trades:
            return signals
        
        analysis = self.analyze_trade_history(self.trade_history)
        
        for symbol, signal_strength in current_positions.items():
            sizing_info = self.get_position_size(signal_strength, account_balance)
            
            signals.append({
                'type': 'KELLY_POSITION_SIZING',
                'symbol': symbol,
                'recommended_size': sizing_info['position_size'],
                'kelly_fraction': sizing_info['kelly_fraction'],
                'signal_strength': signal_strength,
                'analysis': analysis,
                'timestamp': pd.Timestamp.now()
            })
        
        return signals

# Legacy compatibility
def calculate_kelly_fraction(win_rate: float, avg_win: float, avg_loss: float) -> float:
    """Legacy function for backward compatibility"""
    sizer = KellyPositionSizer()
    return sizer.calculate_kelly_fraction(win_rate, avg_win, avg_loss)

def get_position_size(capital: float, win_rate: float, avg_win: float, avg_loss: float) -> float:
    """Legacy function for backward compatibility"""
    sizer = KellyPositionSizer()
    kelly_fraction = sizer.calculate_kelly_fraction(win_rate, avg_win, avg_loss)
    return round(capital * kelly_fraction, 2)
