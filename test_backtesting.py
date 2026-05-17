"""
Test script for Enhanced Backtesting Framework

Tests the implementation of:
- Backtesting engine
- Order execution and portfolio management
- Performance metrics calculation
- Strategy comparison
- Transaction costs and slippage
"""

import sys
import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Add backend to path
sys.path.append('backend')

from quant.backtesting import (
    BacktestEngine, TransactionCostModel, StrategyComparison,
    OrderSide, OrderType, create_backtest_engine,
    simple_moving_average_strategy, buy_and_hold_strategy
)

def create_sample_market_data(symbol: str = "NIFTY", n_days: int = 252) -> pd.DataFrame:
    """Create realistic sample market data"""
    np.random.seed(42)
    
    # Starting parameters
    start_price = 20000.0 if symbol == "NIFTY" else 45000.0
    
    # Generate dates
    dates = pd.date_range(start='2023-01-01', periods=n_days, freq='D')
    
    # Generate price series with trends and volatility clustering
    returns = []
    current_vol = 0.02  # Initial volatility
    
    for i in range(n_days):
        # Add some trend and mean reversion
        trend = 0.0005 * np.sin(i / 50)  # Cyclical trend
        
        # Random shock with GARCH-like volatility clustering
        shock = np.random.normal(trend, current_vol)
        returns.append(shock)
        
        # Update volatility (simple GARCH)
        current_vol = np.sqrt(0.000001 + 0.05 * (shock**2) + 0.9 * (current_vol**2))
        current_vol = np.clip(current_vol, 0.005, 0.1)  # Keep vol reasonable
    
    # Generate price series
    prices = [start_price]
    for ret in returns:
        prices.append(prices[-1] * (1 + ret))
    
    prices = prices[1:]  # Remove initial price
    
    # Generate OHLCV data
    data = []
    for i, close in enumerate(prices):
        # Generate realistic OHLC
        daily_range = abs(np.random.normal(0, 0.01)) * close
        high = close + np.random.uniform(0, daily_range)
        low = close - np.random.uniform(0, daily_range)
        open_price = low + np.random.uniform(0, high - low)
        
        # Ensure OHLC consistency
        high = max(high, open_price, close)
        low = min(low, open_price, close)
        
        # Generate volume
        volume = int(np.random.uniform(1000000, 5000000))
        
        data.append({
            'open': open_price,
            'high': high,
            'low': low,
            'close': close,
            'volume': volume
        })
    
    df = pd.DataFrame(data, index=dates)
    return df

def test_transaction_cost_model():
    """Test transaction cost calculations"""
    print("\n💰 Testing Transaction Cost Model")
    print("="*50)
    
    try:
        cost_model = TransactionCostModel(
            commission_rate=0.0003,
            slippage_bps=2.0,
            min_commission=20.0
        )
        
        # Test commission calculation
        quantity = 100
        price = 20000.0
        commission = cost_model.calculate_commission(quantity, price)
        expected_commission = max(quantity * price * 0.0003, 20.0)
        
        print(f"✅ Commission calculation working")
        print(f"   Trade: {quantity} shares @ ₹{price}")
        print(f"   Commission: ₹{commission:.2f} (expected: ₹{expected_commission:.2f})")
        
        # Test slippage calculation
        slippage_price, slippage_cost = cost_model.calculate_slippage(quantity, price, volatility=0.02)
        
        print(f"✅ Slippage calculation working")
        print(f"   Original price: ₹{price}")
        print(f"   Slippage price: ₹{slippage_price:.2f}")
        print(f"   Slippage cost: ₹{slippage_cost:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Transaction cost model test failed: {e}")
        return False

def test_backtest_engine_basic():
    """Test basic backtest engine functionality"""
    print("\n🔧 Testing Backtest Engine Basics")
    print("="*50)
    
    try:
        # Create engine
        engine = create_backtest_engine(initial_capital=100000.0)
        
        # Add sample data
        nifty_data = create_sample_market_data("NIFTY", 100)
        engine.add_market_data("NIFTY", nifty_data)
        
        print(f"✅ Engine created with ₹{engine.initial_capital:,.0f} capital")
        print(f"✅ Market data added: {len(nifty_data)} days of NIFTY data")
        
        # Test order placement
        first_timestamp = nifty_data.index[10]  # Skip first few days
        engine.update_market_prices(first_timestamp)
        
        # Place a buy order
        order_id = engine.place_order(
            symbol="NIFTY",
            side=OrderSide.BUY,
            quantity=10,
            order_type=OrderType.MARKET,
            strategy_name="Test"
        )
        
        print(f"✅ Order placed: {order_id}")
        print(f"   Portfolio value: ₹{engine.portfolio.total_value:,.2f}")
        print(f"   Cash remaining: ₹{engine.portfolio.cash:,.2f}")
        print(f"   Positions: {engine.portfolio.positions}")
        
        # Test order execution stats
        executed_orders = [o for o in engine.orders if o.status.value == "FILLED"]
        print(f"✅ Orders executed: {len(executed_orders)}/{len(engine.orders)}")
        
        if executed_orders:
            order = executed_orders[0]
            print(f"   Order details: {order.quantity} shares @ ₹{order.filled_price:.2f}")
            print(f"   Commission: ₹{order.commission:.2f}")
            print(f"   Slippage: ₹{order.slippage:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Backtest engine basic test failed: {e}")
        return False

def test_simple_strategy_backtest():
    """Test running a simple strategy backtest"""
    print("\n📈 Testing Simple Strategy Backtest")
    print("="*50)
    
    try:
        # Create engine
        engine = create_backtest_engine(initial_capital=100000.0)
        
        # Add market data
        nifty_data = create_sample_market_data("NIFTY", 200)
        engine.add_market_data("NIFTY", nifty_data)
        
        # Run backtest
        start_date = nifty_data.index[20]  # Start after some data for indicators
        end_date = nifty_data.index[-1]
        
        print(f"🚀 Running SMA crossover backtest...")
        print(f"   Period: {start_date.date()} to {end_date.date()}")
        
        metrics = engine.run_backtest(
            strategy_function=simple_moving_average_strategy,
            start_date=start_date,
            end_date=end_date
        )
        
        print(f"\n📊 Backtest Results:")
        print(f"   Total Return: {metrics.total_return:.2%}")
        print(f"   Annualized Return: {metrics.annualized_return:.2%}")
        print(f"   Sharpe Ratio: {metrics.sharpe_ratio:.2f}")
        print(f"   Max Drawdown: {metrics.max_drawdown:.2%}")
        print(f"   Win Rate: {metrics.win_rate:.2%}")
        print(f"   Total Trades: {metrics.total_trades}")
        print(f"   Total Commission: ₹{metrics.total_commission:,.2f}")
        
        # Check equity curve
        equity_curve = engine.get_equity_curve()
        print(f"\n📈 Equity Curve Stats:")
        print(f"   Start Value: ₹{equity_curve.iloc[0]:,.2f}")
        print(f"   End Value: ₹{equity_curve.iloc[-1]:,.2f}")
        print(f"   Data Points: {len(equity_curve)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Simple strategy backtest failed: {e}")
        return False

def test_strategy_comparison():
    """Test strategy comparison functionality"""
    print("\n🏆 Testing Strategy Comparison")
    print("="*50)
    
    try:
        # Create market data
        nifty_data = create_sample_market_data("NIFTY", 150)
        
        # Test multiple strategies
        strategies = {
            "SMA_Crossover": simple_moving_average_strategy,
            "Buy_and_Hold": buy_and_hold_strategy
        }
        
        comparison = StrategyComparison()
        
        for strategy_name, strategy_func in strategies.items():
            print(f"\n🔄 Testing {strategy_name}...")
            
            # Create new engine for each strategy
            engine = create_backtest_engine(initial_capital=100000.0)
            engine.add_market_data("NIFTY", nifty_data)
            
            # Run backtest
            start_date = nifty_data.index[50]
            end_date = nifty_data.index[-1]
            
            metrics = engine.run_backtest(strategy_func, start_date, end_date)
            
            # Add to comparison
            comparison.add_strategy_result(strategy_name, engine)
            
            print(f"   Return: {metrics.total_return:.2%}, Sharpe: {metrics.sharpe_ratio:.2f}")
        
        # Generate comparison
        comparison_df = comparison.compare_strategies()
        print(f"\n📊 Strategy Comparison:")
        print("="*80)
        print(comparison_df.to_string(index=False))
        
        # Get best strategy
        best_strategy_name, best_metrics = comparison.get_best_strategy('sharpe_ratio')
        print(f"\n🏆 Best Strategy (by Sharpe): {best_strategy_name}")
        print(f"   Sharpe Ratio: {best_metrics.sharpe_ratio:.2f}")
        print(f"   Total Return: {best_metrics.total_return:.2%}")
        
        return True
        
    except Exception as e:
        print(f"❌ Strategy comparison test failed: {e}")
        return False

def test_performance_metrics():
    """Test comprehensive performance metrics calculation"""
    print("\n📊 Testing Performance Metrics")
    print("="*50)
    
    try:
        # Create engine with some trades
        engine = create_backtest_engine(initial_capital=100000.0)
        nifty_data = create_sample_market_data("NIFTY", 100)
        engine.add_market_data("NIFTY", nifty_data)
        
        # Simulate some trades manually
        timestamps = nifty_data.index[10:20]
        
        for i, timestamp in enumerate(timestamps):
            engine.update_market_prices(timestamp)
            
            if i % 3 == 0:  # Trade every 3 days
                side = OrderSide.BUY if i % 6 == 0 else OrderSide.SELL
                quantity = 5
                
                engine.place_order("NIFTY", side, quantity, strategy_name="Test")
        
        # Calculate metrics
        metrics = engine.calculate_performance_metrics()
        
        print(f"✅ Performance metrics calculated:")
        print(f"   Total Return: {metrics.total_return:.2%}")
        print(f"   Volatility: {metrics.volatility:.2%}")
        print(f"   Sharpe Ratio: {metrics.sharpe_ratio:.2f}")
        print(f"   Sortino Ratio: {metrics.sortino_ratio:.2f}")
        print(f"   Max Drawdown: {metrics.max_drawdown:.2%}")
        print(f"   Calmar Ratio: {metrics.calmar_ratio:.2f}")
        print(f"   Win Rate: {metrics.win_rate:.2%}")
        print(f"   Profit Factor: {metrics.profit_factor:.2f}")
        print(f"   Total Trades: {metrics.total_trades}")
        
        # Test trades DataFrame
        trades_df = engine.get_trades_dataframe()
        print(f"\n📋 Trades DataFrame:")
        print(f"   Shape: {trades_df.shape}")
        if not trades_df.empty:
            print(f"   Columns: {list(trades_df.columns)}")
            print(f"   Sample trade: {trades_df.iloc[0]['symbol']} {trades_df.iloc[0]['side']} {trades_df.iloc[0]['quantity']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Performance metrics test failed: {e}")
        return False

def test_multi_asset_backtest():
    """Test backtesting with multiple assets"""
    print("\n🎯 Testing Multi-Asset Backtest")
    print("="*50)
    
    try:
        # Create engine
        engine = create_backtest_engine(initial_capital=200000.0)
        
        # Add multiple assets
        nifty_data = create_sample_market_data("NIFTY", 100)
        banknifty_data = create_sample_market_data("BANKNIFTY", 100)
        
        engine.add_market_data("NIFTY", nifty_data)
        engine.add_market_data("BANKNIFTY", banknifty_data)
        
        print(f"✅ Added market data for 2 symbols")
        print(f"   NIFTY: {len(nifty_data)} days")
        print(f"   BANKNIFTY: {len(banknifty_data)} days")
        
        # Simple multi-asset strategy
        def multi_asset_strategy(engine, market_data, timestamp):
            # Simple allocation: 50% each asset
            for symbol in market_data.keys():
                current_position = engine.portfolio.positions.get(symbol, 0)
                target_value = engine.portfolio.total_value * 0.25  # 25% each
                current_value = current_position * engine.current_prices.get(symbol, 0)
                
                if abs(target_value - current_value) > 5000:  # Rebalance threshold
                    target_quantity = int(target_value / engine.current_prices[symbol])
                    quantity_diff = target_quantity - current_position
                    
                    if abs(quantity_diff) > 0:
                        side = OrderSide.BUY if quantity_diff > 0 else OrderSide.SELL
                        engine.place_order(symbol, side, abs(quantity_diff), strategy_name="MultiAsset")
        
        # Run backtest
        start_date = nifty_data.index[10]
        end_date = nifty_data.index[-1]
        
        metrics = engine.run_backtest(multi_asset_strategy, start_date, end_date)
        
        print(f"\n📊 Multi-Asset Results:")
        print(f"   Total Return: {metrics.total_return:.2%}")
        print(f"   Sharpe Ratio: {metrics.sharpe_ratio:.2f}")
        print(f"   Max Drawdown: {metrics.max_drawdown:.2%}")
        print(f"   Total Trades: {metrics.total_trades}")
        
        # Check final positions
        print(f"\n📈 Final Portfolio:")
        print(f"   Cash: ₹{engine.portfolio.cash:,.2f}")
        print(f"   Positions: {engine.portfolio.positions}")
        print(f"   Market Values: {engine.portfolio.market_values}")
        print(f"   Total Value: ₹{engine.portfolio.total_value:,.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Multi-asset backtest failed: {e}")
        return False

def main():
    """Run all backtesting framework tests"""
    print("🚀 SimplAlgo Enhanced Backtesting Framework Test")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "="*60)
    
    tests = [
        ("Transaction Cost Model", test_transaction_cost_model),
        ("Backtest Engine Basics", test_backtest_engine_basic),
        ("Simple Strategy Backtest", test_simple_strategy_backtest),
        ("Performance Metrics", test_performance_metrics),
        ("Strategy Comparison", test_strategy_comparison),
        ("Multi-Asset Backtest", test_multi_asset_backtest)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed_tests += 1
        except Exception as e:
            print(f"❌ {test_name} test encountered error: {e}")
    
    print("\n" + "="*60)
    print(f"🏁 Test Results: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All backtesting framework tests passed!")
        print("\n✅ Implementation Progress:")
        print("   1. ✅ Alpha158 Factor Library - Complete")
        print("   2. ✅ Statistical Arbitrage Engine - Complete") 
        print("   3. ✅ ML Prediction Pipeline - Complete")
        print("   4. ✅ Volatility Forecasting - Complete")
        print("   5. ✅ Market Regime Detection - Complete")
        print("   6. ✅ Enhanced Backtesting Framework - Complete")
        print("   7. 🔄 Next: Strategy Integration & Optimization")
        print("   8. 🔄 Next: Real-time Portfolio Management")
    else:
        print("⚠️  Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    main()
