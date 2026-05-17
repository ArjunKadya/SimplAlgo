"""
Test Signal Generation with Debug Information
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.quant.master_signal_generator import MasterSignalGenerator
from backend.services.signal_storage_service import signal_storage
import asyncio

async def test_signal_generation_debug():
    print("=== DEBUGGING SIGNAL GENERATION ===")
    
    # Create sample market data
    market_data = {
        'symbol': 'NIFTY',
        'current_price': 24500.0,
        'volume': 1000000,
        'historical_data': None  # This might be the issue
    }
    
    print(f"Market data: {market_data}")
    
    generator = MasterSignalGenerator()
    print("Generator created")
    
    try:
        # Generate signal with debug
        signal = await generator.generate_master_signal(market_data)
        print(f"Signal result: {signal}")
        
        if signal:
            print(f"Signal action: {signal.action}")
            print(f"Signal confidence: {signal.confidence}")
            print(f"Signal reasoning: {signal.reasoning}")
        else:
            print("No signal returned - checking why...")
            
    except Exception as e:
        print(f"Error during signal generation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_signal_generation_debug())
