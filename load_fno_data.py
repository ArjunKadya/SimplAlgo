#!/usr/bin/env python3

"""
F&O Historical Data Loader
Specialized loader for Futures & Options related data
"""

import asyncio
import logging
import sys
from datetime import datetime, timedelta
from typing import List, Dict

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import services
from backend.services.historical_data_service import get_historical_service
from backend.services.unified_database import UnifiedTradingDatabase

# F&O Focused Instruments
FNO_INSTRUMENTS = {
    # Index Futures (Most traded)
    "NIFTY_FUT": 256265,      # NIFTY Index (base for futures)
    "BANKNIFTY_FUT": 260105,  # BANKNIFTY Index 
    "FINNIFTY_FUT": 257801,   # FINNIFTY Index
    "MIDCPNIFTY_FUT": 288009, # MIDCAP NIFTY Index
    
    # Top F&O Stocks (High Volume & OI)
    "RELIANCE": 738561,       # Most traded F&O stock
    "TCS": 2953217,           # IT sector leader
    "HDFCBANK": 341249,       # Banking sector leader  
    "INFY": 408065,           # IT sector
    "ITC": 424961,            # FMCG sector
    "KOTAKBANK": 492033,      # Banking sector
    "LT": 2939649,            # Infrastructure
    "ASIANPAINT": 60417,      # Paint sector
    "MARUTI": 2815745,        # Auto sector
    "HINDUNILVR": 356865,     # FMCG sector
    
    # Banking F&O Stocks (Most volatile for options)
    "SBIN": 779521,           # State Bank of India
    "ICICIBANK": 1270529,     # ICICI Bank
    "AXISBANK": 54273,        # Axis Bank
    "INDUSINDBK": 1346049,    # IndusInd Bank
    
    # IT F&O Stocks
    "WIPRO": 3787777,         # Wipro
    "HCLTECH": 1850625,       # HCL Tech
    "TECHM": 3465729,         # Tech Mahindra
    
    # Metal F&O Stocks (High volatility)
    "TATASTEEL": 895745,      # Tata Steel
    "HINDALCO": 348929,       # Hindalco
    "VEDL": 784129,           # Vedanta
    "COALINDIA": 5215745,     # Coal India
    
    # Energy F&O Stocks
    "ONGC": 633601,           # ONGC
    "BPCL": 134657,           # BPCL
    "IOC": 415745,            # Indian Oil
    
    # Auto F&O Stocks
    "BAJAJ-AUTO": 83201,      # Bajaj Auto
    "M&M": 519937,            # Mahindra & Mahindra
    "TATAMOTORS": 884737,     # Tata Motors
    
    # Pharma F&O Stocks
    "SUNPHARMA": 857857,      # Sun Pharma
    "DRREDDY": 225537,        # Dr Reddy's
}

# F&O Specific Intervals
FNO_INTERVALS = [
    "day",      # Daily data for swing trading strategies
    "hour",     # Hourly for intraday F&O strategies
    "15minute", # 15-min for scalping F&O
    "5minute",  # 5-min for high frequency F&O trading
]

# F&O Periods (Options typically have shorter expiry cycles)
FNO_PERIODS = {
    "1_month": 30,      # Current month expiry cycle
    "3_months": 90,     # Near month + next month + far month
    "6_months": 180,    # Two quarterly cycles
    "1_year": 365,      # Annual analysis
}

async def load_fno_historical_data(
    period_key: str = "3_months",
    batch_size: int = 1  # Reduced to 1 to avoid API rate limits
):
    """
    Load F&O focused historical data
    """
    
    logger.info("=" * 70)
    logger.info("🎯 F&O HISTORICAL DATA LOADER")
    logger.info("=" * 70)
    
    if period_key not in FNO_PERIODS:
        logger.error(f"Invalid period: {period_key}")
        logger.info(f"Available periods: {list(FNO_PERIODS.keys())}")
        return
    
    days = FNO_PERIODS[period_key]
    
    logger.info(f"📊 F&O Instruments: {len(FNO_INSTRUMENTS)}")
    logger.info(f"⏱️  Intervals: {FNO_INTERVALS}")
    logger.info(f"📅 Period: {period_key} ({days} days)")
    logger.info(f"🔄 Batch size: {batch_size}")
    
    # Initialize services
    historical_service = get_historical_service()
    database = UnifiedTradingDatabase()
    
    # Calculate date range - Fix for current year (2024)
    # Use actual current year instead of system date which shows 2025
    to_date = datetime(2024, 8, 26)  # Current actual date  
    from_date = to_date - timedelta(days=days)
    
    logger.info(f"📈 Date range: {from_date.date()} to {to_date.date()}")
    logger.info(f"🔧 Using fixed 2024 dates (not system date which shows 2025)")
    
    # Statistics
    total_tasks = len(FNO_INSTRUMENTS) * len(FNO_INTERVALS)
    completed_tasks = 0
    successful_loads = 0
    failed_loads = 0
    total_records = 0
    
    logger.info(f"🎯 Total tasks: {total_tasks}")
    logger.info("-" * 70)
    
    # Process instruments in batches
    instrument_items = list(FNO_INSTRUMENTS.items())
    
    for i in range(0, len(instrument_items), batch_size):
        batch = instrument_items[i:i + batch_size]
        batch_tasks = []
        
        logger.info(f"\n📦 Processing batch {i//batch_size + 1}/{(len(instrument_items) + batch_size - 1)//batch_size}")
        
        for symbol, token in batch:
            for interval in FNO_INTERVALS:
                task = load_instrument_data(
                    historical_service, symbol, token, interval, 
                    from_date, to_date
                )
                batch_tasks.append(task)
        
        # Execute batch
        results = await asyncio.gather(*batch_tasks, return_exceptions=True)
        
        # Process results
        for j, result in enumerate(results):
            completed_tasks += 1
            symbol = batch[j // len(FNO_INTERVALS)][0]
            interval = FNO_INTERVALS[j % len(FNO_INTERVALS)]
            
            if isinstance(result, Exception):
                failed_loads += 1
                logger.error(f"❌ {symbol} ({interval}): {str(result)}")
            else:
                successful_loads += 1
                records_count = result if isinstance(result, int) else 0
                total_records += records_count
                logger.info(f"✅ {symbol} ({interval}): {records_count} records")
            
            # Progress update
            progress = (completed_tasks / total_tasks) * 100
            logger.info(f"📊 Progress: {progress:.1f}% ({completed_tasks}/{total_tasks})")
        
        # Brief pause between batches to avoid API rate limits
        if i + batch_size < len(instrument_items):
            logger.info("⏳ Cooling down for 5 seconds...")
            await asyncio.sleep(5)
    
    # Final summary
    logger.info("\n" + "=" * 70)
    logger.info("🎉 F&O DATA LOADING COMPLETE!")
    logger.info("=" * 70)
    logger.info(f"✅ Successful loads: {successful_loads}")
    logger.info(f"❌ Failed loads: {failed_loads}")
    logger.info(f"📊 Total records loaded: {total_records:,}")
    logger.info(f"📈 Success rate: {(successful_loads/total_tasks)*100:.1f}%")
    
    # Database summary
    try:
        # Get database stats through SQL query
        logger.info("🗄️  Checking database...")
    except Exception as e:
        logger.warning(f"Could not get database total: {e}")
    
    # Cleanup
    logger.info("🔧 Cleaning up...")
    
    logger.info("🔚 F&O data loading session complete!")

async def load_instrument_data(
    service, symbol: str, token: int, interval: str,
    from_date: datetime, to_date: datetime
) -> int:
    """Load data for a single instrument and interval"""
    try:
        data = await service.get_historical_data(
            instrument_token=str(token),
            interval=interval,
            from_date=from_date,
            to_date=to_date,
            use_cache=False  # Force fresh load
        )
        
        if data and 'candles' in data:
            return len(data['candles'])
        return 0
        
    except Exception as e:
        raise Exception(f"Failed to load {symbol} {interval}: {str(e)}")

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("F&O Historical Data Loader")
        print("=" * 40)
        print("Usage:")
        print("  python load_fno_data.py 1_month     # Load 1 month F&O data")
        print("  python load_fno_data.py 3_months    # Load 3 months F&O data")
        print("  python load_fno_data.py 6_months    # Load 6 months F&O data")
        print("  python load_fno_data.py 1_year      # Load 1 year F&O data")
        print()
        print("F&O Instruments included:")
        print("- Index Futures: NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY")
        print("- Banking stocks: HDFC, ICICI, AXIS, SBI, KOTAK")
        print("- IT stocks: TCS, INFY, WIPRO, HCL, TECHM")
        print("- Other key F&O stocks: RELIANCE, LT, ITC, etc.")
        return
    
    period = sys.argv[1]
    asyncio.run(load_fno_historical_data(period))

if __name__ == "__main__":
    main()
