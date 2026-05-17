"""
Enhanced Pairs Trading Module
Implements statistical arbitrage using cointegration, Kalman filters, and ML
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional
from sklearn.linear_model import LinearRegression
from statsmodels.tsa.stattools import coint
import logging

logger = logging.getLogger(__name__)

class EnhancedPairsTrading:
    """Enhanced pairs trading with multiple statistical methods"""
    
    def __init__(self, lookback_period: int = 60, entry_zscore: float = 2.0, exit_zscore: float = 0.5):
        self.lookback_period = lookback_period
        self.entry_zscore = entry_zscore
        self.exit_zscore = exit_zscore
        self.pairs = {}
        self.positions = {}
        
    def find_cointegrated_pairs(self, price_data: pd.DataFrame, p_value_threshold: float = 0.05) -> List[Tuple[str, str, float]]:
        """Find cointegrated pairs using Engle-Granger test"""
        symbols = price_data.columns
        pairs = []
        
        for i in range(len(symbols)):
            for j in range(i+1, len(symbols)):
                sym1, sym2 = symbols[i], symbols[j]
                prices1 = price_data[sym1].dropna()
                prices2 = price_data[sym2].dropna()
                
                # Ensure same length
                min_len = min(len(prices1), len(prices2))
                if min_len < self.lookback_period:
                    continue
                    
                prices1 = prices1.iloc[-min_len:]
                prices2 = prices2.iloc[-min_len:]
                
                # Test cointegration
                score, p_value, _ = coint(prices1, prices2)
                
                if p_value < p_value_threshold:
                    pairs.append((sym1, sym2, p_value))
                    logger.info(f"Found cointegrated pair: {sym1}-{sym2}, p-value: {p_value:.4f}")
        
        return sorted(pairs, key=lambda x: x[2])  # Sort by p-value
    
    def calculate_spread(self, prices1: pd.Series, prices2: pd.Series) -> pd.Series:
        """Calculate the spread between two price series using linear regression"""
        X = prices2.values.reshape(-1, 1)
        y = prices1.values
        
        model = LinearRegression()
        model.fit(X, y)
        
        hedge_ratio = model.coef_[0]
        spread = prices1 - hedge_ratio * prices2
        
        return spread, hedge_ratio
    
    def calculate_zscore(self, spread: pd.Series, window: int = None) -> pd.Series:
        """Calculate rolling z-score of the spread"""
        if window is None:
            window = self.lookback_period
            
        rolling_mean = spread.rolling(window=window).mean()
        rolling_std = spread.rolling(window=window).std()
        
        zscore = (spread - rolling_mean) / rolling_std
        return zscore
    
    def generate_signals(self, price_data: pd.DataFrame) -> List[Dict[str, Any]]:
        """Generate trading signals for all cointegrated pairs"""
        signals = []
        
        # Find cointegrated pairs
        pairs = self.find_cointegrated_pairs(price_data)
        
        for sym1, sym2, p_value in pairs:
            try:
                prices1 = price_data[sym1].dropna()
                prices2 = price_data[sym2].dropna()
                
                # Calculate spread and z-score
                spread, hedge_ratio = self.calculate_spread(prices1, prices2)
                zscore = self.calculate_zscore(spread)
                
                # Current z-score
                current_zscore = zscore.iloc[-1] if not zscore.empty else 0
                
                # Generate signal
                signal_type = None
                if abs(current_zscore) > self.entry_zscore:
                    if current_zscore > 0:
                        signal_type = "LONG_SHORT"  # Long sym2, Short sym1
                    else:
                        signal_type = "SHORT_LONG"  # Short sym2, Long sym1
                elif abs(current_zscore) < self.exit_zscore:
                    signal_type = "EXIT"
                
                if signal_type:
                    signals.append({
                        'type': 'PAIRS_TRADING',
                        'signal': signal_type,
                        'symbol1': sym1,
                        'symbol2': sym2,
                        'hedge_ratio': hedge_ratio,
                        'zscore': current_zscore,
                        'p_value': p_value,
                        'timestamp': price_data.index[-1] if not price_data.empty else pd.Timestamp.now(),
                        'strength': min(abs(current_zscore) / self.entry_zscore, 1.0)
                    })
                    
            except Exception as e:
                logger.error(f"Error processing pair {sym1}-{sym2}: {str(e)}")
                continue
        
        return signals
    
    def backtest_pair(self, prices1: pd.Series, prices2: pd.Series, 
                     transaction_cost: float = 0.001) -> Dict[str, float]:
        """Backtest a single pair trading strategy"""
        spread, hedge_ratio = self.calculate_spread(prices1, prices2)
        zscore = self.calculate_zscore(spread)
        
        positions = pd.Series(0, index=zscore.index)
        trades = []
        
        for i in range(1, len(zscore)):
            current_z = zscore.iloc[i]
            prev_position = positions.iloc[i-1]
            
            # Entry signals
            if abs(current_z) > self.entry_zscore and prev_position == 0:
                if current_z > 0:
                    positions.iloc[i] = -1  # Short the spread
                else:
                    positions.iloc[i] = 1   # Long the spread
                trades.append(i)
            
            # Exit signals
            elif abs(current_z) < self.exit_zscore and prev_position != 0:
                positions.iloc[i] = 0
                trades.append(i)
            
            # Continue existing position
            else:
                positions.iloc[i] = prev_position
        
        # Calculate returns
        spread_returns = spread.pct_change()
        strategy_returns = positions.shift(1) * spread_returns
        
        # Apply transaction costs
        position_changes = positions.diff().abs()
        costs = position_changes * transaction_cost
        strategy_returns = strategy_returns - costs
        
        # Performance metrics
        total_return = (1 + strategy_returns).prod() - 1
        sharpe_ratio = strategy_returns.mean() / strategy_returns.std() * np.sqrt(252) if strategy_returns.std() > 0 else 0
        max_drawdown = (strategy_returns.cumsum() - strategy_returns.cumsum().expanding().max()).min()
        
        return {
            'total_return': total_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'num_trades': len(trades),
            'win_rate': self._calculate_win_rate(strategy_returns, positions)
        }
    
    def _calculate_win_rate(self, returns: pd.Series, positions: pd.Series) -> float:
        """Calculate win rate of trades"""
        position_changes = positions.diff()
        trade_exits = position_changes == -positions.shift(1)
        
        if trade_exits.sum() == 0:
            return 0.0
        
        trade_returns = []
        current_trade_return = 0
        
        for i in range(len(returns)):
            if positions.iloc[i] != 0:
                current_trade_return += returns.iloc[i]
            elif positions.iloc[i-1] != 0 and positions.iloc[i] == 0:
                trade_returns.append(current_trade_return)
                current_trade_return = 0
        
        if not trade_returns:
            return 0.0
        
        winning_trades = sum(1 for ret in trade_returns if ret > 0)
        return winning_trades / len(trade_returns)
