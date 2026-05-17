"""
Historical Data Service with SQLite Caching
Optimized for quantitative analysis and fast backtesting
"""

import sqlite3
import pandas as pd
import asyncio
import aiofiles
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from pathlib import Path
import json
import logging
from dataclasses import dataclass

from backend.api.kite_v3_client import KiteConnectV3, KiteV3Config
from backend.config.zerodha_config import zerodha_config

logger = logging.getLogger(__name__)

@dataclass
class HistoricalCandle:
    """Historical candle data structure"""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    instrument_token: int
    interval: str

@dataclass
class DataCacheInfo:
    """Cache metadata"""
    instrument_token: int
    interval: str
    first_timestamp: datetime
    last_timestamp: datetime
    total_records: int
    last_updated: datetime
    data_quality: float  # 0.0 to 1.0

class HistoricalDataService:
    """
    High-performance historical data service with SQLite caching
    Designed for quantitative analysis and backtesting
    """
    
    def __init__(self, db_path: str = "db/unified_trading.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self.kite_client = None
        self._init_database()
        
    def _init_database(self):
        """Initialize SQLite database with optimized schema"""
        conn = sqlite3.connect(self.db_path)
        
        # Main historical data table with optimized indexes
        conn.execute("""
            CREATE TABLE IF NOT EXISTS historical_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                instrument_token INTEGER NOT NULL,
                interval TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(instrument_token, interval, timestamp)
            )
        """)
        
        # Cache metadata table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cache_metadata (
                instrument_token INTEGER NOT NULL,
                interval TEXT NOT NULL,
                first_timestamp DATETIME NOT NULL,
                last_timestamp DATETIME NOT NULL,
                total_records INTEGER NOT NULL,
                last_updated DATETIME NOT NULL,
                data_quality REAL DEFAULT 1.0,
                PRIMARY KEY (instrument_token, interval)
            )
        """)
        
        # Optimized indexes for fast queries
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_historical_token_interval_time 
            ON historical_data(instrument_token, interval, timestamp)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_historical_timestamp 
            ON historical_data(timestamp)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_cache_updated 
            ON cache_metadata(last_updated)
        """)
        
        conn.commit()
        conn.close()
        
        logger.info(f"Historical data database initialized at {self.db_path}")
    
    async def get_historical_data(
        self, 
        instrument_token: int,
        interval: str = "day",
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        use_cache: bool = True,
        force_refresh: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Get historical data with intelligent caching
        
        Args:
            instrument_token: Instrument token
            interval: Data interval (minute, day, etc.)
            from_date: Start date (default: 1 year ago)
            to_date: End date (default: today)
            use_cache: Whether to use cached data
            force_refresh: Force API fetch even if cached
            
        Returns:
            List of OHLCV data dictionaries
        """
        
        # Default date range
        if not to_date:
            to_date = datetime.now()
        if not from_date:
            from_date = to_date - timedelta(days=365)
            
        logger.info(f"Fetching historical data for {instrument_token} ({interval}) from {from_date} to {to_date}")
        
        # Check cache first (unless force refresh)
        if use_cache and not force_refresh:
            cached_data = await self._get_cached_data(instrument_token, interval, from_date, to_date)
            if cached_data:
                logger.info(f"Returning {len(cached_data)} cached records")
                return cached_data
        
        # Fetch from API and cache
        try:
            api_data = await self._fetch_from_api(instrument_token, interval, from_date, to_date)
            if api_data:
                await self._cache_data(instrument_token, interval, api_data)
                logger.info(f"Fetched and cached {len(api_data)} records from API")
                return api_data
            else:
                # Fallback to any cached data if API fails
                cached_data = await self._get_cached_data(instrument_token, interval, from_date, to_date)
                if cached_data:
                    logger.warning("API failed, returning cached data")
                    return cached_data
                    
        except Exception as e:
            logger.error(f"Error fetching from API: {e}")
            # Fallback to cached data
            cached_data = await self._get_cached_data(instrument_token, interval, from_date, to_date)
            if cached_data:
                logger.warning("API error, returning cached data")
                return cached_data
        
        # Generate sample data as last resort
        logger.warning("No data available, generating sample data")
        return await self._generate_sample_data(instrument_token, interval, from_date, to_date)
    
    async def _get_cached_data(
        self, 
        instrument_token: int, 
        interval: str, 
        from_date: datetime, 
        to_date: datetime
    ) -> Optional[List[Dict[str, Any]]]:
        """Get data from SQLite cache"""
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        
        try:
            # Check cache coverage
            cache_info = conn.execute("""
                SELECT * FROM cache_metadata 
                WHERE instrument_token = ? AND interval = ?
            """, (instrument_token, interval)).fetchone()
            
            if not cache_info:
                return None
                
            # Check if cache covers the requested date range
            cache_start = datetime.fromisoformat(cache_info['first_timestamp'])
            cache_end = datetime.fromisoformat(cache_info['last_timestamp'])
            
            if cache_start > from_date or cache_end < to_date:
                logger.info("Cache doesn't cover full date range")
                return None
            
            # Check if cache is recent (within 1 day for daily data, 1 hour for intraday)
            last_updated = datetime.fromisoformat(cache_info['last_updated'])
            max_age = timedelta(days=1) if interval == 'day' else timedelta(hours=1)
            
            if datetime.now() - last_updated > max_age:
                logger.info("Cache is stale")
                return None
            
            # Fetch cached data
            cursor = conn.execute("""
                SELECT timestamp, open, high, low, close, volume
                FROM historical_data
                WHERE instrument_token = ? AND interval = ?
                AND timestamp BETWEEN ? AND ?
                ORDER BY timestamp ASC
            """, (instrument_token, interval, from_date.isoformat(), to_date.isoformat()))
            
            data = []
            for row in cursor.fetchall():
                data.append({
                    'timestamp': row['timestamp'],
                    'open': row['open'],
                    'high': row['high'],
                    'low': row['low'],
                    'close': row['close'],
                    'volume': row['volume']
                })
            
            return data if data else None
            
        finally:
            conn.close()
    
    async def _fetch_from_api(
        self, 
        instrument_token: int, 
        interval: str, 
        from_date: datetime, 
        to_date: datetime
    ) -> Optional[List[Dict[str, Any]]]:
        """Fetch data from Kite API"""
        
        if not self.kite_client:
            # Initialize with config
            config = KiteV3Config(
                api_key=zerodha_config.API_KEY,
                api_secret=zerodha_config.API_SECRET,
                access_token=zerodha_config.ACCESS_TOKEN,
                base_url="https://api.kite.trade"
            )
            self.kite_client = KiteConnectV3(config)
            
            # CRITICAL: Set the access token to update authentication headers
            if zerodha_config.ACCESS_TOKEN:
                await self.kite_client.set_access_token(zerodha_config.ACCESS_TOKEN)
                logger.info(f"Kite client initialized with access token: {zerodha_config.ACCESS_TOKEN[:15]}...")
            else:
                logger.error("No access token available for Kite API")
                return None
        
        try:
            # Use the existing Kite API endpoint
            data = await self.kite_client.get_historical_data(
                instrument_token=str(instrument_token),
                interval=interval,
                from_date=from_date,
                to_date=to_date
            )
            
            # Better error handling for API response
            if data is None:
                logger.warning(f"API returned None for {instrument_token}")
                return None
                
            if not isinstance(data, dict):
                logger.warning(f"API returned non-dict response: {type(data)}")
                return None
                
            # Handle successful API response structure
            if 'status' in data and data['status'] == 'success':
                if 'data' in data and data['data'] is not None:
                    # Check if data has candles directly or nested
                    if 'candles' in data['data']:
                        candles = data['data']['candles']
                    else:
                        candles = data['data']  # Sometimes candles are directly in data
                        
                    if candles and isinstance(candles, list):
                        logger.info(f"✅ API returned {len(candles)} real candles for {instrument_token}")
                        return candles
                    else:
                        logger.warning(f"No candles found in API response for {instrument_token}")
                        return None
                else:
                    logger.warning(f"No data field in API response for {instrument_token}")
                    return None
            else:
                # Log the actual API error for debugging
                error_msg = data.get('message', 'Unknown API error')
                logger.warning(f"API response missing expected structure for {instrument_token}: {data}")
                return None
            
        except Exception as e:
            logger.error(f"API fetch failed: {e}")
            return None
    
    async def _cache_data(self, instrument_token: int, interval: str, data: List[Dict[str, Any]]):
        """Cache data in SQLite with metadata"""
        
        if not data:
            return
            
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Clear existing data for this instrument/interval
            conn.execute("""
                DELETE FROM historical_data 
                WHERE instrument_token = ? AND interval = ?
            """, (instrument_token, interval))
            
            # Insert new data
            for candle in data:
                conn.execute("""
                    INSERT OR REPLACE INTO historical_data 
                    (instrument_token, interval, timestamp, open, high, low, close, volume)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    instrument_token,
                    interval,
                    candle['timestamp'],
                    candle['open'],
                    candle['high'],
                    candle['low'],
                    candle['close'],
                    candle['volume']
                ))
            
            # Update metadata
            first_timestamp = min(candle['timestamp'] for candle in data)
            last_timestamp = max(candle['timestamp'] for candle in data)
            
            conn.execute("""
                INSERT OR REPLACE INTO cache_metadata
                (instrument_token, interval, first_timestamp, last_timestamp, 
                 total_records, last_updated, data_quality)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                instrument_token,
                interval,
                first_timestamp,
                last_timestamp,
                len(data),
                datetime.now().isoformat(),
                1.0  # Assume good quality for API data
            ))
            
            conn.commit()
            logger.info(f"Cached {len(data)} records for {instrument_token}")
            
        finally:
            conn.close()
    
    async def _generate_sample_data(
        self, 
        instrument_token: int, 
        interval: str, 
        from_date: datetime, 
        to_date: datetime
    ) -> List[Dict[str, Any]]:
        """Generate realistic sample data for development"""
        
        # Generate date range
        if interval == 'day':
            freq = 'D'
        elif interval == 'hour':
            freq = 'H'
        else:
            freq = '15T'  # 15-minute default
            
        dates = pd.date_range(start=from_date, end=to_date, freq=freq)
        
        # Generate realistic OHLCV data
        base_price = 24000 if instrument_token == 256265 else 50000  # NIFTY vs BANKNIFTY
        
        data = []
        current_price = base_price
        
        for date in dates:
            # Random walk with volatility
            if NUMPY_AVAILABLE:
                change_pct = np.random.normal(0, 0.02)  # 2% daily volatility
                high_volatility = abs(np.random.normal(0, 0.01))
                low_volatility = abs(np.random.normal(0, 0.01))
                volume = int(np.random.normal(1000000, 200000))
            else:
                change_pct = random.gauss(0, 0.02)
                high_volatility = abs(random.gauss(0, 0.01))
                low_volatility = abs(random.gauss(0, 0.01))
                volume = int(random.gauss(1000000, 200000))
            
            open_price = current_price
            close_price = open_price * (1 + change_pct)
            
            # Generate high/low with some randomness
            high_price = max(open_price, close_price) * (1 + high_volatility)
            low_price = min(open_price, close_price) * (1 - low_volatility)
            
            data.append({
                'timestamp': date.isoformat(),
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': max(volume, 100000)
            })
            
            current_price = close_price
        
        return data
    
    async def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Get cache metadata
            cache_stats = conn.execute("""
                SELECT 
                    COUNT(*) as total_instruments,
                    SUM(total_records) as total_records,
                    MIN(first_timestamp) as earliest_data,
                    MAX(last_timestamp) as latest_data
                FROM cache_metadata
            """).fetchone()
            
            # Get database size
            db_size = self.db_path.stat().st_size if self.db_path.exists() else 0
            
            return {
                'total_instruments': cache_stats[0],
                'total_records': cache_stats[1] or 0,
                'earliest_data': cache_stats[2],
                'latest_data': cache_stats[3],
                'database_size_mb': round(db_size / (1024 * 1024), 2),
                'cache_file': str(self.db_path)
            }
            
        finally:
            conn.close()
    
    async def clear_cache(self, instrument_token: Optional[int] = None, interval: Optional[str] = None):
        """Clear cache (optionally for specific instrument/interval)"""
        
        conn = sqlite3.connect(self.db_path)
        
        try:
            if instrument_token and interval:
                # Clear specific instrument/interval
                conn.execute("""
                    DELETE FROM historical_data 
                    WHERE instrument_token = ? AND interval = ?
                """, (instrument_token, interval))
                
                conn.execute("""
                    DELETE FROM cache_metadata 
                    WHERE instrument_token = ? AND interval = ?
                """, (instrument_token, interval))
                
                logger.info(f"Cleared cache for {instrument_token} ({interval})")
                
            else:
                # Clear all cache
                conn.execute("DELETE FROM historical_data")
                conn.execute("DELETE FROM cache_metadata")
                logger.info("Cleared all cache")
            
            conn.commit()
            
        finally:
            conn.close()

# Global instance
_historical_service = None

def get_historical_service() -> HistoricalDataService:
    """Get global historical data service instance"""
    global _historical_service
    if _historical_service is None:
        _historical_service = HistoricalDataService()
    return _historical_service

# Import numpy for sample data generation
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    logger.warning("NumPy not available, using basic random for sample data generation")
    NUMPY_AVAILABLE = False
    import random
