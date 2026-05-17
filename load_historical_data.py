#!/usr/bin/env python3

"""
Historical Data Batch Loader
Loads 6 months of historical data for quantitative analysis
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

# Key instruments for Indian markets
INSTRUMENTS = {
    "NIFTY": 256265,
    "BANKNIFTY": 260105,
    "FINNIFTY": 257801,
    "MIDCPNIFTY": 288009,
    "SENSEX": 265,
    "BANKEX": 275,
    # Add more key stocks
    "RELIANCE": 738561,
    "TCS": 2953217,
    "HDFCBANK": 341249,
    "INFY": 408065,
    "HINDUNILVR": 356865,
    "ITC": 424961,
    "KOTAKBANK": 492033,
    "LT": 2939649,
    "ASIANPAINT": 60417,
    "MARUTI": 2815745
}

# Intervals for comprehensive analysis
INTERVALS = [
    "day",      # Daily data for long-term analysis
    "hour",     # Hourly for intraday patterns
    "15minute", # 15-min for short-term strategies
    "5minute",  # 5-min for scalping strategies
]

# Data periods
PERIODS = {
    "6_months": 180,   # 6 months for main analysis
    "1_year": 365,     # 1 year for extended backtesting
    "2_years": 730,    # 2 years for robust model training
}

async def load_historical_data(
    instruments: Dict[str, int],
    intervals: List[str],
    days: int,
    batch_size: int = 5
):
    """
    Load historical data in batches for multiple instruments and intervals
    """
    
    logger.info("=" * 60)
    logger.info("HISTORICAL DATA BATCH LOADER")
    logger.info("=" * 60)
    logger.info(f"Instruments: {len(instruments)}")
    logger.info(f"Intervals: {intervals}")
    logger.info(f"Period: {days} days")
    logger.info(f"Batch size: {batch_size}")
    
    # Initialize services
    historical_service = get_historical_service()
    database = UnifiedTradingDatabase()
    
    # Calculate date range
    to_date = datetime.now()
    from_date = to_date - timedelta(days=days)
    
    logger.info(f"Date range: {from_date.date()} to {to_date.date()}")
    
    # Batch processing
    total_tasks = len(instruments) * len(intervals)
    completed_tasks = 0
    successful_loads = 0
    failed_loads = 0
    
    # Process in batches to avoid overwhelming the API
    instrument_items = list(instruments.items())
    
    for i in range(0, len(instrument_items), batch_size):
        batch = instrument_items[i:i + batch_size]
        
        logger.info(f"\n📦 Processing batch {i//batch_size + 1}/{(len(instrument_items) + batch_size - 1)//batch_size}")
        
        # Process all intervals for current batch
        for interval in intervals:
            tasks = []
            
            for symbol, token in batch:
                task = load_instrument_data(
                    historical_service, database, symbol, token, 
                    interval, from_date, to_date
                )
                tasks.append(task)
            
            # Execute batch concurrently
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            for j, result in enumerate(results):
                symbol, token = batch[j]
                completed_tasks += 1
                
                if isinstance(result, Exception):
                    logger.error(f"❌ {symbol} ({interval}): {result}")
                    failed_loads += 1
                elif result and isinstance(result, tuple) and len(result) == 2:
                    records, source = result
                    logger.info(f"✅ {symbol} ({interval}): {records} records from {source}")
                    successful_loads += 1
                else:
                    logger.warning(f"⚠️ {symbol} ({interval}): No data returned")
                    failed_loads += 1
                
                # Progress update
                progress = (completed_tasks / total_tasks) * 100
                logger.info(f"Progress: {progress:.1f}% ({completed_tasks}/{total_tasks})")
            
            # Rate limiting - pause between intervals
            if interval != intervals[-1]:
                logger.info("⏳ Pausing 2 seconds between intervals...")
                await asyncio.sleep(2)
        
        # Longer pause between batches
        if i + batch_size < len(instrument_items):
            logger.info("⏳ Pausing 5 seconds between batches...")
            await asyncio.sleep(5)
    
    # Final summary
    logger.info("\n" + "=" * 60)
    logger.info("BATCH LOADING COMPLETE")
    logger.info("=" * 60)
    logger.info(f"✅ Successful: {successful_loads}")
    logger.info(f"❌ Failed: {failed_loads}")
    logger.info(f"📊 Success Rate: {(successful_loads/(successful_loads+failed_loads)*100):.1f}%")
    
    return successful_loads, failed_loads

async def load_instrument_data(
    historical_service, database, symbol: str, token: int, 
    interval: str, from_date: datetime, to_date: datetime
):
    """Load data for a single instrument and interval"""
    
    try:
        # Get historical data
        data = await historical_service.get_historical_data(
            instrument_token=token,
            interval=interval,
            from_date=from_date,
            to_date=to_date,
            force_refresh=True  # Force fresh API data
        )
        
        if data:
            # Prepare for database storage
            db_data = []
            for record in data:
                db_record = {
                    'instrument_token': token,
                    'symbol': symbol,
                    'interval': interval,
                    'timestamp': record['timestamp'],
                    'open': record['open'],
                    'high': record['high'],
                    'low': record['low'],
                    'close': record['close'],
                    'volume': record['volume'],
                    'data_source': 'kite_api',
                    'quality_score': 1.0
                }
                db_data.append(db_record)
            
            # Store in database
            await database.store_historical_data(db_data, replace_existing=True)
            
            return len(data), "API"
        else:
            return 0, "No Data"
            
    except Exception as e:
        raise Exception(f"Failed to load {symbol} ({interval}): {str(e)}")

async def verify_data_coverage():
    """Verify the data coverage after loading"""
    
    logger.info("\n📊 VERIFYING DATA COVERAGE")
    logger.info("-" * 40)
    
    database = UnifiedTradingDatabase()
    
    # Check data coverage for each instrument and interval
    for symbol, token in INSTRUMENTS.items():
        for interval in INTERVALS:
            try:
                data = await database.get_historical_data(
                    instrument_token=token,
                    interval=interval,
                    limit=5
                )
                
                if data:
                    latest = data[0]['timestamp']
                    logger.info(f"✅ {symbol:12} ({interval:8}): Latest = {latest}")
                else:
                    logger.warning(f"❌ {symbol:12} ({interval:8}): No data found")
                    
            except Exception as e:
                logger.error(f"❌ {symbol:12} ({interval:8}): Error - {e}")

async def main():
    """Main execution function"""
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python load_historical_data.py 6_months    # Load 6 months")
        print("  python load_historical_data.py 1_year      # Load 1 year")
        print("  python load_historical_data.py 2_years     # Load 2 years")
        print("  python load_historical_data.py all         # Load all periods")
        sys.exit(1)
    
    period = sys.argv[1]
    
    if period == "all":
        # Load all periods
        for period_name, days in PERIODS.items():
            logger.info(f"\n🚀 Loading {period_name} ({days} days)")
            await load_historical_data(INSTRUMENTS, INTERVALS, days)
    elif period in PERIODS:
        days = PERIODS[period]
        logger.info(f"🚀 Loading {period} ({days} days)")
        await load_historical_data(INSTRUMENTS, INTERVALS, days)
    else:
        logger.error(f"Invalid period: {period}")
        logger.error(f"Valid options: {list(PERIODS.keys())} or 'all'")
        sys.exit(1)
    
    # Verify data coverage
    await verify_data_coverage()
    
    logger.info("\n🎉 Historical data loading complete!")
    logger.info("Your platform now has comprehensive data for quantitative analysis!")

if __name__ == "__main__":
    asyncio.run(main())
