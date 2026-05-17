"""
Enhanced Backtesting Framework for Quantitative Trading Strategies

This module provides comprehensive backtesting capabilities including:
- Event-driven backtesting engine
- Performance analytics and attribution
- Risk metrics calculation
- Strategy comparison and optimization
- Monte Carlo simulation
- Walk-forward analysis

Expected Features:
- Realistic transaction costs and slippage
- Multiple timeframe support
- Options strategy backtesting
- Risk-adjusted performance metrics
- Strategy correlation analysis
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any, Union, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import warnings
warnings.filterwarnings('ignore')


class OrderStatus(Enum):
    """Order execution status"""
    PENDING = "PENDING"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class OrderType(Enum):
    """Order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    STOP_LIMIT = "STOP_LIMIT"


class OrderSide(Enum):
    """Order side"""
    BUY = "BUY"
    SELL = "SELL"


@dataclass
class Order:
    """Order representation"""
    order_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int
    price: Optional[float] = None
    stop_price: Optional[float] = None
    timestamp: Optional[datetime] = None
    status: OrderStatus = OrderStatus.PENDING
    filled_quantity: int = 0
    filled_price: Optional[float] = None
    commission: float = 0.0
    slippage: float = 0.0


@dataclass
class Trade:
    """Completed trade record"""
    trade_id: str
    symbol: str
    side: OrderSide
    quantity: int
    entry_price: float
    exit_price: Optional[float] = None
    entry_time: Optional[datetime] = None
    exit_time: Optional[datetime] = None
    pnl: float = 0.0
    commission: float = 0.0
    slippage: float = 0.0
    strategy_name: str = ""
    
    @property
    def is_open(self) -> bool:
        """Check if trade is still open"""
        return self.exit_price is None
    
    @property
    def duration_hours(self) -> float:
        """Trade duration in hours"""
        if self.entry_time and self.exit_time:
            return (self.exit_time - self.entry_time).total_seconds() / 3600
        return 0.0


@dataclass
class Portfolio:
    """Portfolio state"""
    cash: float = 100000.0
    positions: Dict[str, int] = field(default_factory=dict)
    market_values: Dict[str, float] = field(default_factory=dict)
    margin_used: float = 0.0
    total_commission: float = 0.0
    total_slippage: float = 0.0
    
    @property
    def total_value(self) -> float:
        """Total portfolio value"""
        return self.cash + sum(self.market_values.values())
    
    @property
    def available_cash(self) -> float:
        """Available cash for trading"""
        return max(0, self.cash - self.margin_used)


@dataclass
class PerformanceMetrics:
    """Comprehensive performance metrics"""
    total_return: float
    annualized_return: float
    volatility: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    calmar_ratio: float
    win_rate: float
    profit_factor: float
    avg_win: float
    avg_loss: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    largest_win: float
    largest_loss: float
    avg_trade_duration: float
    total_commission: float
    total_slippage: float
    
    def __str__(self) -> str:
        """String representation of metrics"""
        return f"""
Performance Metrics:
==================
Total Return: {self.total_return:.2%}
Annualized Return: {self.annualized_return:.2%}
Volatility: {self.volatility:.2%}
Sharpe Ratio: {self.sharpe_ratio:.2f}
Sortino Ratio: {self.sortino_ratio:.2f}
Max Drawdown: {self.max_drawdown:.2%}
Calmar Ratio: {self.calmar_ratio:.2f}
Win Rate: {self.win_rate:.2%}
Profit Factor: {self.profit_factor:.2f}
Total Trades: {self.total_trades}
Commission: ${self.total_commission:,.2f}
"""


class TransactionCostModel:
    """Transaction cost and slippage model"""
    
    def __init__(self, 
                 commission_rate: float = 0.0003,  # 0.03% per trade
                 slippage_bps: float = 2.0,        # 2 basis points slippage
                 min_commission: float = 20.0):    # Minimum commission
        self.commission_rate = commission_rate
        self.slippage_bps = slippage_bps / 10000  # Convert to decimal
        self.min_commission = min_commission
    
    def calculate_commission(self, quantity: int, price: float) -> float:
        """Calculate commission for trade"""
        notional = abs(quantity) * price
        commission = max(notional * self.commission_rate, self.min_commission)
        return commission
    
    def calculate_slippage(self, quantity: int, price: float, volatility: float = 0.02) -> Tuple[float, float]:
        """Calculate slippage and adjusted price"""
        # Market impact model: slippage increases with order size and volatility
        market_impact = self.slippage_bps * (1 + volatility) * np.sqrt(abs(quantity) / 1000)
        
        # Apply slippage based on order direction
        if quantity > 0:  # Buy order
            slippage_price = price * (1 + market_impact)
        else:  # Sell order
            slippage_price = price * (1 - market_impact)
        
        slippage_cost = abs(quantity) * abs(slippage_price - price)
        
        return slippage_price, slippage_cost


class BacktestEngine:
    """Main backtesting engine"""
    
    def __init__(self, 
                 initial_capital: float = 100000.0,
                 transaction_cost_model: Optional[TransactionCostModel] = None):
        
        self.initial_capital = initial_capital
        self.portfolio = Portfolio(cash=initial_capital)
        self.transaction_cost_model = transaction_cost_model or TransactionCostModel()
        
        # Tracking
        self.orders: List[Order] = []
        self.trades: List[Trade] = []
        self.portfolio_history: List[Dict[str, Any]] = []
        self.current_timestamp: Optional[datetime] = None
        
        # Market data
        self.market_data: Dict[str, pd.DataFrame] = {}
        self.current_prices: Dict[str, float] = {}
        
        # Performance tracking
        self.equity_curve: pd.Series = pd.Series(dtype=float)
        
    def add_market_data(self, symbol: str, data: pd.DataFrame):
        """Add market data for backtesting"""
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        
        if not all(col in data.columns for col in required_columns):
            raise ValueError(f"Market data must contain columns: {required_columns}")
        
        self.market_data[symbol] = data.copy()
        
    def place_order(self, symbol: str, side: OrderSide, quantity: int, 
                   order_type: OrderType = OrderType.MARKET, 
                   price: Optional[float] = None,
                   strategy_name: str = "") -> str:
        """Place an order"""
        order_id = f"ORDER_{len(self.orders):06d}"
        
        order = Order(
            order_id=order_id,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            timestamp=self.current_timestamp
        )
        
        self.orders.append(order)
        
        # Try to execute immediately if market order
        if order_type == OrderType.MARKET:
            self._execute_order(order, strategy_name)
        
        return order_id
    
    def _execute_order(self, order: Order, strategy_name: str = ""):
        """Execute an order"""
        if order.symbol not in self.current_prices:
            order.status = OrderStatus.REJECTED
            return
        
        current_price = self.current_prices[order.symbol]
        
        # Calculate execution price with slippage
        execution_price, slippage_cost = self.transaction_cost_model.calculate_slippage(
            order.quantity if order.side == OrderSide.BUY else -order.quantity,
            current_price
        )
        
        # Calculate commission
        commission = self.transaction_cost_model.calculate_commission(
            order.quantity, execution_price
        )
        
        # Check if we have enough cash/margin
        required_cash = order.quantity * execution_price + commission
        if order.side == OrderSide.BUY and required_cash > self.portfolio.available_cash:
            order.status = OrderStatus.REJECTED
            return
        
        # Execute the order
        order.status = OrderStatus.FILLED
        order.filled_quantity = order.quantity
        order.filled_price = execution_price
        order.commission = commission
        order.slippage = slippage_cost
        
        # Update portfolio
        self._update_portfolio(order, strategy_name)
    
    def _update_portfolio(self, order: Order, strategy_name: str):
        """Update portfolio after order execution"""
        symbol = order.symbol
        side_multiplier = 1 if order.side == OrderSide.BUY else -1
        quantity_change = order.filled_quantity * side_multiplier
        
        # Update position
        current_position = self.portfolio.positions.get(symbol, 0)
        new_position = current_position + quantity_change
        
        if new_position == 0:
            self.portfolio.positions.pop(symbol, None)
            self.portfolio.market_values.pop(symbol, None)
        else:
            self.portfolio.positions[symbol] = new_position
            self.portfolio.market_values[symbol] = new_position * self.current_prices[symbol]
        
        # Update cash
        cash_change = -(order.filled_quantity * order.filled_price * side_multiplier)
        cash_change -= (order.commission + order.slippage)
        
        self.portfolio.cash += cash_change
        self.portfolio.total_commission += order.commission
        self.portfolio.total_slippage += order.slippage
        
        # Create trade record
        self._create_trade_record(order, strategy_name)
    
    def _create_trade_record(self, order: Order, strategy_name: str):
        """Create trade record from order"""
        # For simplicity, treating each order as a separate trade
        # In reality, you'd match buy/sell orders to create round-trip trades
        
        trade_id = f"TRADE_{len(self.trades):06d}"
        
        side_multiplier = 1 if order.side == OrderSide.BUY else -1
        
        trade = Trade(
            trade_id=trade_id,
            symbol=order.symbol,
            side=order.side,
            quantity=order.filled_quantity,
            entry_price=order.filled_price,
            entry_time=order.timestamp,
            commission=order.commission,
            slippage=order.slippage,
            strategy_name=strategy_name
        )
        
        self.trades.append(trade)
    
    def update_market_prices(self, timestamp: datetime):
        """Update current market prices"""
        self.current_timestamp = timestamp
        
        for symbol, data in self.market_data.items():
            if timestamp in data.index:
                self.current_prices[symbol] = data.loc[timestamp, 'close']
                
                # Update market values for existing positions
                if symbol in self.portfolio.positions:
                    self.portfolio.market_values[symbol] = (
                        self.portfolio.positions[symbol] * self.current_prices[symbol]
                    )
        
        # Record portfolio value
        self.equity_curve[timestamp] = self.portfolio.total_value
        
        # Record portfolio snapshot
        self.portfolio_history.append({
            'timestamp': timestamp,
            'total_value': self.portfolio.total_value,
            'cash': self.portfolio.cash,
            'positions': self.portfolio.positions.copy(),
            'market_values': self.portfolio.market_values.copy()
        })
    
    def run_backtest(self, strategy_function: Callable, start_date: datetime, end_date: datetime):
        """Run backtest with given strategy"""
        if not self.market_data:
            raise ValueError("No market data provided")
        
        # Get all timestamps from market data
        all_timestamps = set()
        for data in self.market_data.values():
            all_timestamps.update(data.index)
        
        # Filter timestamps by date range
        timestamps = sorted([ts for ts in all_timestamps if start_date <= ts <= end_date])
        
        print(f"Running backtest from {start_date} to {end_date}")
        print(f"Processing {len(timestamps)} timestamps...")
        
        for i, timestamp in enumerate(timestamps):
            self.update_market_prices(timestamp)
            
            # Get current market data slice
            current_data = {}
            for symbol, data in self.market_data.items():
                if timestamp in data.index:
                    # Provide data up to current timestamp (no lookahead bias)
                    historical_data = data.loc[:timestamp]
                    current_data[symbol] = historical_data
            
            # Call strategy function
            if current_data:
                try:
                    strategy_function(self, current_data, timestamp)
                except Exception as e:
                    print(f"Strategy error at {timestamp}: {e}")
            
            # Progress update
            if i % 50 == 0:
                progress = (i + 1) / len(timestamps) * 100
                print(f"Progress: {progress:.1f}% - Portfolio Value: ${self.portfolio.total_value:,.2f}")
        
        print("Backtest completed!")
        return self.calculate_performance_metrics()
    
    def calculate_performance_metrics(self) -> PerformanceMetrics:
        """Calculate comprehensive performance metrics"""
        if len(self.equity_curve) < 2:
            # Return default metrics if insufficient data
            return PerformanceMetrics(
                total_return=0.0, annualized_return=0.0, volatility=0.0,
                sharpe_ratio=0.0, sortino_ratio=0.0, max_drawdown=0.0,
                calmar_ratio=0.0, win_rate=0.0, profit_factor=0.0,
                avg_win=0.0, avg_loss=0.0, total_trades=0,
                winning_trades=0, losing_trades=0, largest_win=0.0,
                largest_loss=0.0, avg_trade_duration=0.0,
                total_commission=0.0, total_slippage=0.0
            )
        
        # Calculate returns
        returns = self.equity_curve.pct_change().dropna()
        
        # Basic metrics
        total_return = (self.equity_curve.iloc[-1] / self.initial_capital) - 1
        
        # Annualized return
        years = len(self.equity_curve) / 252  # Assuming daily data
        annualized_return = (1 + total_return) ** (1/years) - 1 if years > 0 else 0
        
        # Volatility
        volatility = returns.std() * np.sqrt(252)
        
        # Sharpe ratio
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0
        
        # Sortino ratio
        downside_returns = returns[returns < 0]
        downside_vol = downside_returns.std() * np.sqrt(252) if len(downside_returns) > 0 else 0.01
        sortino_ratio = annualized_return / downside_vol if downside_vol > 0 else 0
        
        # Maximum drawdown
        peak = self.equity_curve.expanding().max()
        drawdown = (self.equity_curve - peak) / peak
        max_drawdown = drawdown.min()
        
        # Calmar ratio
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Trade-based metrics
        completed_trades = [t for t in self.trades if not t.is_open]
        
        if completed_trades:
            trade_pnls = [t.pnl for t in completed_trades]
            winning_trades = len([pnl for pnl in trade_pnls if pnl > 0])
            losing_trades = len([pnl for pnl in trade_pnls if pnl < 0])
            total_trades = len(completed_trades)
            
            win_rate = winning_trades / total_trades if total_trades > 0 else 0
            
            gross_profit = sum([pnl for pnl in trade_pnls if pnl > 0])
            gross_loss = abs(sum([pnl for pnl in trade_pnls if pnl < 0]))
            profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
            
            avg_win = gross_profit / winning_trades if winning_trades > 0 else 0
            avg_loss = gross_loss / losing_trades if losing_trades > 0 else 0
            
            largest_win = max(trade_pnls) if trade_pnls else 0
            largest_loss = min(trade_pnls) if trade_pnls else 0
            
            # Average trade duration
            durations = [t.duration_hours for t in completed_trades if t.duration_hours > 0]
            avg_trade_duration = np.mean(durations) if durations else 0
        else:
            winning_trades = losing_trades = total_trades = 0
            win_rate = profit_factor = avg_win = avg_loss = 0
            largest_win = largest_loss = avg_trade_duration = 0
        
        return PerformanceMetrics(
            total_return=total_return,
            annualized_return=annualized_return,
            volatility=volatility,
            sharpe_ratio=sharpe_ratio,
            sortino_ratio=sortino_ratio,
            max_drawdown=max_drawdown,
            calmar_ratio=calmar_ratio,
            win_rate=win_rate,
            profit_factor=profit_factor,
            avg_win=avg_win,
            avg_loss=avg_loss,
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            largest_win=largest_win,
            largest_loss=largest_loss,
            avg_trade_duration=avg_trade_duration,
            total_commission=self.portfolio.total_commission,
            total_slippage=self.portfolio.total_slippage
        )
    
    def get_equity_curve(self) -> pd.Series:
        """Get equity curve as pandas Series"""
        return self.equity_curve.copy()
    
    def get_trades_dataframe(self) -> pd.DataFrame:
        """Get trades as DataFrame"""
        if not self.trades:
            return pd.DataFrame()
        
        trades_data = []
        for trade in self.trades:
            trades_data.append({
                'trade_id': trade.trade_id,
                'symbol': trade.symbol,
                'side': trade.side.value,
                'quantity': trade.quantity,
                'entry_price': trade.entry_price,
                'exit_price': trade.exit_price,
                'entry_time': trade.entry_time,
                'exit_time': trade.exit_time,
                'pnl': trade.pnl,
                'commission': trade.commission,
                'slippage': trade.slippage,
                'strategy_name': trade.strategy_name,
                'duration_hours': trade.duration_hours
            })
        
        return pd.DataFrame(trades_data)


class StrategyComparison:
    """Compare multiple trading strategies"""
    
    def __init__(self):
        self.strategy_results: Dict[str, PerformanceMetrics] = {}
        self.equity_curves: Dict[str, pd.Series] = {}
    
    def add_strategy_result(self, strategy_name: str, backtest_engine: BacktestEngine):
        """Add strategy results for comparison"""
        self.strategy_results[strategy_name] = backtest_engine.calculate_performance_metrics()
        self.equity_curves[strategy_name] = backtest_engine.get_equity_curve()
    
    def compare_strategies(self) -> pd.DataFrame:
        """Generate strategy comparison table"""
        if not self.strategy_results:
            return pd.DataFrame()
        
        comparison_data = []
        for strategy_name, metrics in self.strategy_results.items():
            comparison_data.append({
                'Strategy': strategy_name,
                'Total Return': f"{metrics.total_return:.2%}",
                'Annualized Return': f"{metrics.annualized_return:.2%}",
                'Volatility': f"{metrics.volatility:.2%}",
                'Sharpe Ratio': f"{metrics.sharpe_ratio:.2f}",
                'Max Drawdown': f"{metrics.max_drawdown:.2%}",
                'Win Rate': f"{metrics.win_rate:.2%}",
                'Profit Factor': f"{metrics.profit_factor:.2f}",
                'Total Trades': metrics.total_trades
            })
        
        return pd.DataFrame(comparison_data)
    
    def get_best_strategy(self, metric: str = 'sharpe_ratio') -> Tuple[str, PerformanceMetrics]:
        """Get best strategy based on specified metric"""
        if not self.strategy_results:
            raise ValueError("No strategy results available")
        
        best_strategy = max(
            self.strategy_results.items(),
            key=lambda x: getattr(x[1], metric)
        )
        
        return best_strategy


# Example strategy functions for testing
def simple_moving_average_strategy(engine: BacktestEngine, market_data: Dict[str, pd.DataFrame], timestamp: datetime):
    """Simple moving average crossover strategy"""
    for symbol, data in market_data.items():
        if len(data) < 50:  # Need enough data for indicators
            continue
        
        # Calculate moving averages
        data['sma_20'] = data['close'].rolling(20).mean()
        data['sma_50'] = data['close'].rolling(50).mean()
        
        # Current values
        current_sma_20 = data['sma_20'].iloc[-1]
        current_sma_50 = data['sma_50'].iloc[-1]
        prev_sma_20 = data['sma_20'].iloc[-2] if len(data) > 1 else current_sma_20
        prev_sma_50 = data['sma_50'].iloc[-2] if len(data) > 1 else current_sma_50
        
        current_position = engine.portfolio.positions.get(symbol, 0)
        
        # Golden cross - buy signal
        if (current_sma_20 > current_sma_50 and prev_sma_20 <= prev_sma_50 and current_position <= 0):
            # Close short position if any
            if current_position < 0:
                engine.place_order(symbol, OrderSide.BUY, abs(current_position), strategy_name="SMA_Crossover")
            
            # Open long position
            position_size = int(engine.portfolio.available_cash * 0.1 / engine.current_prices[symbol])
            if position_size > 0:
                engine.place_order(symbol, OrderSide.BUY, position_size, strategy_name="SMA_Crossover")
        
        # Death cross - sell signal
        elif (current_sma_20 < current_sma_50 and prev_sma_20 >= prev_sma_50 and current_position >= 0):
            # Close long position if any
            if current_position > 0:
                engine.place_order(symbol, OrderSide.SELL, current_position, strategy_name="SMA_Crossover")
            
            # Open short position
            position_size = int(engine.portfolio.available_cash * 0.1 / engine.current_prices[symbol])
            if position_size > 0:
                engine.place_order(symbol, OrderSide.SELL, position_size, strategy_name="SMA_Crossover")


def buy_and_hold_strategy(engine: BacktestEngine, market_data: Dict[str, pd.DataFrame], timestamp: datetime):
    """Simple buy and hold strategy"""
    for symbol in market_data.keys():
        current_position = engine.portfolio.positions.get(symbol, 0)
        
        # Buy once at the beginning
        if current_position == 0 and engine.portfolio.available_cash > 10000:
            position_size = int(engine.portfolio.available_cash * 0.5 / engine.current_prices[symbol])
            if position_size > 0:
                engine.place_order(symbol, OrderSide.BUY, position_size, strategy_name="BuyAndHold")
            break  # Only buy once


# Factory function
def create_backtest_engine(initial_capital: float = 100000.0, 
                          commission_rate: float = 0.0003,
                          slippage_bps: float = 2.0) -> BacktestEngine:
    """Factory function to create backtest engine"""
    cost_model = TransactionCostModel(
        commission_rate=commission_rate,
        slippage_bps=slippage_bps
    )
    
    return BacktestEngine(
        initial_capital=initial_capital,
        transaction_cost_model=cost_model
    )
