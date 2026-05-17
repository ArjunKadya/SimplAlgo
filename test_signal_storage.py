"""
Test Signal Generation and Storage
"""
import asyncio
from backend.quant.comprehensive_strategy_engine import ComprehensiveStrategyEngine
from backend.services.signal_storage_service import SignalStorageService
import pandas as pd

async def test_signal_generation():
    print('Testing signal generation and storage...')
    
    # Initialize services
    signal_storage = SignalStorageService()
    engine = ComprehensiveStrategyEngine(signal_storage)
    
    # Create sample market data
    market_data = {
        'nifty_data': pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01', periods=50, freq='D'),
            'open': 24000 + pd.Series(range(50)),
            'high': 24100 + pd.Series(range(50)),
            'low': 23900 + pd.Series(range(50)),
            'close': 24050 + pd.Series(range(50)),
            'volume': [100000] * 50
        })
    }
    
    print('Generating master signal...')
    master_signal = await engine.generate_master_signal(market_data, 1000000)
    
    if master_signal:
        print(f'Generated signal: {master_signal.action.value} for {master_signal.symbol}')
        print(f'Confidence: {master_signal.confidence:.2%}')
        print(f'Reasoning: {master_signal.reasoning[:100]}...')
    else:
        print('No signal generated')
    
    # Check database
    print('Checking database...')
    summary = signal_storage.get_signal_summary()
    print(f'Strategy signals: {summary["strategy_signals"]}')
    
    if summary['strategy_signals'] > 0:
        recent = signal_storage.get_strategy_signals(limit=3)
        print('Recent signals:')
        for signal in recent[:3]:
            print(f'  - {signal["strategy_name"]} | {signal["symbol"]} | {signal["signal_type"]}')
    
if __name__ == "__main__":
    asyncio.run(test_signal_generation())
