"""
Test Signal Generation with Proper Market Data Format
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
import numpy as np
from backend.quant.comprehensive_strategy_engine import ComprehensiveStrategyEngine
from backend.services.signal_storage_service import signal_storage
import asyncio

async def test_comprehensive_signals():
    print("=== TESTING COMPREHENSIVE SIGNAL GENERATION ===")
    
    # Create proper market data with pandas DataFrames
    dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
    
    # Generate realistic equity data
    equity_data = pd.DataFrame({
        'open': np.random.normal(24400, 100, 30),
        'high': np.random.normal(24500, 100, 30),
        'low': np.random.normal(24300, 100, 30),
        'close': np.random.normal(24400, 100, 30),
        'volume': np.random.randint(1000000, 5000000, 30)
    }, index=dates)
    
    # Ensure high >= open, close and low <= open, close
    equity_data['high'] = np.maximum(equity_data['high'], np.maximum(equity_data['open'], equity_data['close']))
    equity_data['low'] = np.minimum(equity_data['low'], np.minimum(equity_data['open'], equity_data['close']))
    
    market_data = {
        'equity_data': equity_data
    }
    
    print(f"Created market data with {len(equity_data)} rows")
    print(f"Latest close price: {equity_data['close'].iloc[-1]:.2f}")
    
    # Initialize comprehensive strategy engine
    try:
        engine = ComprehensiveStrategyEngine(signal_storage=signal_storage)
        print("Strategy engine initialized")
        
        # Generate signals
        print("Generating comprehensive signals...")
        signals = await engine.generate_comprehensive_signals(market_data)
        print(f"Generated {len(signals)} individual strategy signals")
        
        if signals:
            for signal in signals[:3]:  # Show first 3
                print(f"- {signal.get('strategy', 'unknown')} | {signal.get('signal', 'unknown')} | confidence: {signal.get('confidence', 0):.3f}")
        
        # Generate master signal
        print("\nGenerating master signal...")
        master_signal = await engine.generate_master_signal(market_data)
        
        if master_signal:
            print(f"Master Signal Generated!")
            print(f"- Action: {master_signal.action}")
            print(f"- Confidence: {master_signal.confidence:.3f}")
            print(f"- Symbol: {master_signal.symbol}")
            print(f"- Reasoning: {master_signal.reasoning[:100]}...")
        else:
            print("No master signal generated")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Check database
    print("\n=== CHECKING DATABASE ===")
    summary = signal_storage.get_signal_summary()
    print(f"Strategy signals in DB: {summary['strategy_signals']}")
    
    if summary['strategy_signals'] > 0:
        recent_signals = signal_storage.get_strategy_signals(limit=3)
        for signal in recent_signals:
            print(f"- {signal['strategy_name']} | {signal['symbol']} | {signal['signal_type']} | {signal['timestamp']}")

if __name__ == "__main__":
    asyncio.run(test_comprehensive_signals())
