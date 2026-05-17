"""
Smart Data Service with Historical Fallback
Implements the recommended architecture: SQLite Cache + API Fetch + Intelligent Fallbacks
"""

import asyncio
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, time
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
import json

logger = logging.getLogger(__name__)

class DataSource(Enum):
    """Data source types"""
    LIVE_API = "live_api"
    HISTORICAL_CACHE = "historical_cache"
    GENERATED_HISTORICAL = "generated_historical"
    FALLBACK_SAMPLE = "fallback_sample"

class MarketSession(Enum):
    """Market session states"""
    LIVE = "live"           # 9:15 AM - 3:30 PM
    AFTER_HOURS = "after_hours"  # After 3:30 PM
    PRE_MARKET = "pre_market"    # Before 9:15 AM
    WEEKEND = "weekend"          # Saturday/Sunday

@dataclass
class DataQuality:
    """Data quality metrics"""
    source: DataSource
    freshness: float        # 0.0 to 1.0 (how recent)
    completeness: float     # 0.0 to 1.0 (data coverage)
    accuracy: float         # 0.0 to 1.0 (estimated accuracy)
    timestamp: datetime
    
class SmartDataService:
    """
    Intelligent data service with automatic fallback strategy
    - Live API during market hours
    - Historical cache for analysis
    - Generated historical for development
    - Smart gap filling and updates
    """
    
    def __init__(self, db_path: str = "db/unified_trading.db"):
        self.db_path = db_path
        self.historical_service = None  # Will be set from historical_data_service
        self._init_smart_database()
        
    def _init_smart_database(self):
        """Initialize enhanced database with metadata tracking"""
        conn = sqlite3.connect(self.db_path)
        
        # Enhanced historical data table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS smart_historical_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                instrument_token INTEGER NOT NULL,
                symbol TEXT NOT NULL,
                interval TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume INTEGER NOT NULL,
                source TEXT NOT NULL,
                quality_score REAL DEFAULT 1.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(instrument_token, interval, timestamp)
            )
        """)
        
        # Data source metadata
        conn.execute("""
            CREATE TABLE IF NOT EXISTS data_source_metadata (
                instrument_token INTEGER NOT NULL,
                symbol TEXT NOT NULL,
                interval TEXT NOT NULL,
                last_live_update DATETIME,
                last_api_fetch DATETIME,
                total_records INTEGER DEFAULT 0,
                data_gaps INTEGER DEFAULT 0,
                quality_score REAL DEFAULT 1.0,
                is_active BOOLEAN DEFAULT 1,
                PRIMARY KEY (instrument_token, interval)
            )
        """)
        
        # Market session tracking
        conn.execute("""
            CREATE TABLE IF NOT EXISTS market_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                session_type TEXT NOT NULL,
                start_time DATETIME NOT NULL,
                end_time DATETIME NOT NULL,
                is_trading_day BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(date, session_type)
            )
        """)
        
        # Performance indexes
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_smart_token_interval_time 
            ON smart_historical_data(instrument_token, interval, timestamp DESC)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_smart_source_quality 
            ON smart_historical_data(source, quality_score DESC)
        """)
        
        conn.commit()
        conn.close()
        
        logger.info("Smart data service database initialized")
    
    def get_current_market_session(self) -> MarketSession:
        """Determine current market session"""
        now = datetime.now()
        
        # Check if weekend
        if now.weekday() >= 5:  # Saturday = 5, Sunday = 6
            return MarketSession.WEEKEND
            
        # Market hours: 9:15 AM to 3:30 PM
        market_open = time(9, 15)
        market_close = time(15, 30)
        current_time = now.time()
        
        if market_open <= current_time <= market_close:
            return MarketSession.LIVE
        elif current_time < market_open:
            return MarketSession.PRE_MARKET
        else:
            return MarketSession.AFTER_HOURS
    
    async def get_smart_historical_data(
        self,
        instrument_token: int,
        symbol: str,
        interval: str = "day",
        days: int = 30,
        force_live: bool = False
    ) -> Tuple[List[Dict[str, Any]], DataQuality]:
        """
        Get historical data with intelligent source selection
        
        Priority:
        1. Live API (if market hours and force_live)
        2. Recent cache (if available and fresh)
        3. Historical cache + API updates
        4. Generated historical data
        """
        
        session = self.get_current_market_session()
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        logger.info(f"Smart data request: {symbol} ({interval}) - Session: {session.value}")
        
        # Strategy 1: Live API (enhanced conditions)
        should_use_live = (
            force_live or 
            (session == MarketSession.LIVE and interval in ["minute", "5minute", "15minute", "hour"]) or
            (session in [MarketSession.LIVE, MarketSession.AFTER_HOURS] and interval == "day")
        )
        
        if should_use_live:
            try:
                logger.info(f"Attempting live API fetch for {symbol} ({interval})")
                live_data, quality = await self._fetch_live_api_data(
                    instrument_token, symbol, interval, from_date, to_date
                )
                if live_data:
                    await self._cache_smart_data(live_data, instrument_token, symbol, interval, DataSource.LIVE_API)
                    logger.info(f"Successfully using live API data for {symbol}")
                    return live_data, quality
                else:
                    logger.warning(f"Live API returned no data for {symbol}")
            except Exception as e:
                logger.warning(f"Live API failed: {e}")
        
        # Strategy 2: Fresh cache check
        cached_data, cache_quality = await self._get_smart_cached_data(
            instrument_token, symbol, interval, from_date, to_date
        )
        
        if cached_data and cache_quality.freshness > 0.8:
            logger.info("Using fresh cached data")
            return cached_data, cache_quality
        
        # Strategy 3: Update cache with API data
        if session != MarketSession.WEEKEND:
            try:
                api_data, api_quality = await self._fetch_api_with_cache_update(
                    instrument_token, symbol, interval, from_date, to_date
                )
                if api_data:
                    return api_data, api_quality
            except Exception as e:
                logger.warning(f"API update failed: {e}")
        
        # Strategy 4: Use existing cache (even if stale)
        if cached_data:
            logger.info("Using stale cached data")
            return cached_data, cache_quality
            
        # Strategy 5: Generate realistic historical data
        logger.info("Generating historical data")
        generated_data, gen_quality = await self._generate_smart_historical_data(
            instrument_token, symbol, interval, from_date, to_date
        )
        
        # Cache generated data for future use
        await self._cache_smart_data(generated_data, instrument_token, symbol, interval, DataSource.GENERATED_HISTORICAL)
        
        return generated_data, gen_quality
    
    async def _fetch_live_api_data(
        self, 
        instrument_token: int, 
        symbol: str, 
        interval: str, 
        from_date: datetime, 
        to_date: datetime
    ) -> Tuple[Optional[List[Dict[str, Any]]], DataQuality]:
        """Fetch data from live API using Historical Data Service"""
        
        try:
            # Use the working Historical Data Service with live API
            if not self.historical_service:
                from backend.services.historical_data_service import get_historical_service
                self.historical_service = get_historical_service()
            
            logger.info(f"Fetching live API data for {symbol} ({instrument_token}) - {interval}")
            
            # Get live data from Historical Data Service (which has working Kite API)
            data = await self.historical_service.get_historical_data(
                instrument_token=instrument_token,
                interval=interval,
                from_date=from_date,
                to_date=to_date,
                force_refresh=True  # Force fresh API call
            )
            
            if data:
                logger.info(f"Successfully fetched {len(data)} live records for {symbol}")
                return data, DataQuality(
                    source=DataSource.LIVE_API,
                    freshness=1.0,
                    completeness=1.0,
                    accuracy=1.0,
                    timestamp=datetime.now()
                )
            else:
                logger.warning(f"No live data returned for {symbol}")
                return None, DataQuality(
                    source=DataSource.LIVE_API,
                    freshness=0.0,
                    completeness=0.0,
                    accuracy=0.0,
                    timestamp=datetime.now()
                )
            
        except Exception as e:
            logger.error(f"Live API fetch failed: {e}")
            return None, DataQuality(
                source=DataSource.LIVE_API,
                freshness=0.0,
                completeness=0.0,
                accuracy=0.0,
                timestamp=datetime.now()
            )
    
    async def _get_smart_cached_data(
        self,
        instrument_token: int,
        symbol: str,
        interval: str,
        from_date: datetime,
        to_date: datetime
    ) -> Tuple[Optional[List[Dict[str, Any]]], DataQuality]:
        """Get data from smart cache with quality assessment"""
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        
        try:
            # Get metadata
            metadata = conn.execute("""
                SELECT * FROM data_source_metadata 
                WHERE instrument_token = ? AND interval = ?
            """, (instrument_token, interval)).fetchone()
            
            if not metadata:
                return None, DataQuality(
                    source=DataSource.HISTORICAL_CACHE,
                    freshness=0.0,
                    completeness=0.0,
                    accuracy=0.0,
                    timestamp=datetime.now()
                )
            
            # Get cached data
            cursor = conn.execute("""
                SELECT timestamp, open, high, low, close, volume, source, quality_score
                FROM smart_historical_data
                WHERE instrument_token = ? AND interval = ?
                AND timestamp BETWEEN ? AND ?
                ORDER BY timestamp ASC
            """, (instrument_token, interval, from_date.isoformat(), to_date.isoformat()))
            
            data = []
            total_quality = 0.0
            
            for row in cursor.fetchall():
                data.append({
                    'timestamp': row['timestamp'],
                    'open': row['open'],
                    'high': row['high'],
                    'low': row['low'],
                    'close': row['close'],
                    'volume': row['volume']
                })
                total_quality += row['quality_score']
            
            if not data:
                return None, DataQuality(
                    source=DataSource.HISTORICAL_CACHE,
                    freshness=0.0,
                    completeness=0.0,
                    accuracy=0.0,
                    timestamp=datetime.now()
                )
            
            # Calculate quality metrics
            avg_quality = total_quality / len(data)
            
            # Calculate freshness (based on last update)
            last_update = datetime.fromisoformat(metadata['last_api_fetch']) if metadata['last_api_fetch'] else datetime.min
            hours_old = (datetime.now() - last_update).total_seconds() / 3600
            freshness = max(0.0, 1.0 - (hours_old / 24))  # Decay over 24 hours
            
            # Calculate completeness (data coverage)
            expected_points = self._calculate_expected_data_points(from_date, to_date, interval)
            completeness = min(1.0, len(data) / expected_points) if expected_points > 0 else 0.0
            
            quality = DataQuality(
                source=DataSource.HISTORICAL_CACHE,
                freshness=freshness,
                completeness=completeness,
                accuracy=avg_quality,
                timestamp=last_update
            )
            
            return data, quality
            
        finally:
            conn.close()
    
    async def _fetch_api_with_cache_update(
        self,
        instrument_token: int,
        symbol: str,
        interval: str,
        from_date: datetime,
        to_date: datetime
    ) -> Tuple[Optional[List[Dict[str, Any]]], DataQuality]:
        """Fetch from API and update cache"""
        
        # This would use the historical_data_service
        try:
            if not self.historical_service:
                from backend.services.historical_data_service import get_historical_service
                self.historical_service = get_historical_service()
            
            # Try to get data from historical service
            data = await self.historical_service.get_historical_data(
                instrument_token=instrument_token,
                interval=interval,
                from_date=from_date,
                to_date=to_date,
                force_refresh=False
            )
            
            if data:
                # Update smart cache
                await self._cache_smart_data(data, instrument_token, symbol, interval, DataSource.HISTORICAL_CACHE)
                
                quality = DataQuality(
                    source=DataSource.HISTORICAL_CACHE,
                    freshness=1.0,
                    completeness=1.0,
                    accuracy=0.9,  # Historical API data is quite accurate
                    timestamp=datetime.now()
                )
                
                return data, quality
            
        except Exception as e:
            logger.error(f"API with cache update failed: {e}")
        
        return None, DataQuality(
            source=DataSource.HISTORICAL_CACHE,
            freshness=0.0,
            completeness=0.0,
            accuracy=0.0,
            timestamp=datetime.now()
        )
    
    async def _generate_smart_historical_data(
        self,
        instrument_token: int,
        symbol: str,
        interval: str,
        from_date: datetime,
        to_date: datetime
    ) -> Tuple[List[Dict[str, Any]], DataQuality]:
        """Generate realistic historical data based on symbol characteristics"""
        
        # Base prices for different instruments
        base_prices = {
            'NIFTY': 24000,
            'BANKNIFTY': 52000,
            'FINNIFTY': 22000,
            'SENSEX': 80000
        }
        
        # Get base price
        base_price = base_prices.get(symbol, 24000)
        
        # Generate time series
        if interval == 'day':
            freq = 'D'
            volatility = 0.015  # 1.5% daily
        elif interval == 'hour':
            freq = 'H'
            volatility = 0.008  # 0.8% hourly
        elif interval == '5minute':
            freq = '5T'
            volatility = 0.003  # 0.3% per 5min
        else:
            freq = '15T'
            volatility = 0.005
        
        dates = pd.date_range(start=from_date, end=to_date, freq=freq)
        
        # Generate realistic price movement using geometric Brownian motion
        np.random.seed(42 + instrument_token)  # Consistent data for same instrument
        
        data = []
        current_price = base_price
        
        for i, date in enumerate(dates):
            # Add some intraday patterns
            time_factor = 1.0
            if interval in ['hour', '5minute', '15minute']:
                hour = date.hour
                # Higher volatility at market open/close
                if hour in [9, 10, 15]:
                    time_factor = 1.5
                elif hour in [12, 13]:  # Lunch time lower volatility
                    time_factor = 0.7
            
            # Generate price movement
            drift = 0.0001  # Small positive drift
            shock = np.random.normal(0, volatility * time_factor)
            
            price_change = drift + shock
            new_price = current_price * (1 + price_change)
            
            # Generate OHLC
            open_price = current_price
            close_price = new_price
            
            # Generate high/low with realistic spreads
            spread_factor = abs(shock) + 0.001
            high_price = max(open_price, close_price) * (1 + spread_factor * 0.5)
            low_price = min(open_price, close_price) * (1 - spread_factor * 0.5)
            
            # Generate volume with patterns
            base_volume = 1000000 if symbol == 'NIFTY' else 500000
            volume_variation = np.random.lognormal(0, 0.5)
            volume = int(base_volume * volume_variation)
            
            data.append({
                'timestamp': date.isoformat(),
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': max(volume, 10000)
            })
            
            current_price = close_price
        
        quality = DataQuality(
            source=DataSource.GENERATED_HISTORICAL,
            freshness=1.0,  # Freshly generated
            completeness=1.0,  # Complete dataset
            accuracy=0.7,  # Generated data, reasonably realistic
            timestamp=datetime.now()
        )
        
        return data, quality
    
    async def _cache_smart_data(
        self,
        data: List[Dict[str, Any]],
        instrument_token: int,
        symbol: str,
        interval: str,
        source: DataSource
    ):
        """Cache data with metadata"""
        
        if not data:
            return
            
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Insert/update data
            for candle in data:
                conn.execute("""
                    INSERT OR REPLACE INTO smart_historical_data 
                    (instrument_token, symbol, interval, timestamp, open, high, low, close, volume, source, quality_score, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    instrument_token,
                    symbol,
                    interval,
                    candle['timestamp'],
                    candle['open'],
                    candle['high'],
                    candle['low'],
                    candle['close'],
                    candle['volume'],
                    source.value,
                    1.0 if source == DataSource.LIVE_API else 0.8,
                    datetime.now().isoformat()
                ))
            
            # Update metadata
            conn.execute("""
                INSERT OR REPLACE INTO data_source_metadata
                (instrument_token, symbol, interval, last_api_fetch, total_records, quality_score)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                instrument_token,
                symbol,
                interval,
                datetime.now().isoformat(),
                len(data),
                1.0 if source == DataSource.LIVE_API else 0.8
            ))
            
            conn.commit()
            logger.info(f"Cached {len(data)} records for {symbol} ({interval})")
            
        finally:
            conn.close()
    
    def _calculate_expected_data_points(self, from_date: datetime, to_date: datetime, interval: str) -> int:
        """Calculate expected number of data points for given period"""
        
        delta = to_date - from_date
        
        if interval == 'day':
            return delta.days
        elif interval == 'hour':
            return int(delta.total_seconds() / 3600)
        elif interval == '5minute':
            return int(delta.total_seconds() / 300)
        elif interval == '15minute':
            return int(delta.total_seconds() / 900)
        else:
            return int(delta.total_seconds() / 900)  # Default to 15min
    
    async def get_data_quality_report(self) -> Dict[str, Any]:
        """Get comprehensive data quality report"""
        
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Get overall statistics
            stats = conn.execute("""
                SELECT 
                    COUNT(DISTINCT instrument_token) as total_instruments,
                    COUNT(DISTINCT interval) as total_intervals,
                    COUNT(*) as total_records,
                    AVG(quality_score) as avg_quality,
                    source,
                    COUNT(*) as source_count
                FROM smart_historical_data
                GROUP BY source
            """).fetchall()
            
            # Get freshness by instrument
            freshness = conn.execute("""
                SELECT 
                    symbol,
                    interval,
                    last_api_fetch,
                    total_records,
                    quality_score
                FROM data_source_metadata
                ORDER BY last_api_fetch DESC
            """).fetchall()
            
            return {
                'timestamp': datetime.now().isoformat(),
                'market_session': self.get_current_market_session().value,
                'source_distribution': [dict(row) for row in stats],
                'instrument_freshness': [dict(row) for row in freshness],
                'recommendations': self._generate_data_recommendations()
            }
            
        finally:
            conn.close()
    
    def _generate_data_recommendations(self) -> List[str]:
        """Generate data quality recommendations"""
        
        session = self.get_current_market_session()
        recommendations = []
        
        if session == MarketSession.LIVE:
            recommendations.append("✅ Market is live - real-time data available")
        elif session == MarketSession.AFTER_HOURS:
            recommendations.append("🌙 After hours - using latest cached data")
        elif session == MarketSession.WEEKEND:
            recommendations.append("📅 Weekend - using historical data for analysis")
        
        recommendations.extend([
            "💾 Cache is automatically updated during market hours",
            "📊 Historical data provides realistic analysis scenarios",
            "🔄 Data quality improves with API connectivity"
        ])
        
        return recommendations

# Global smart data service instance
_smart_data_service = None

def get_smart_data_service() -> SmartDataService:
    """Get global smart data service instance"""
    global _smart_data_service
    if _smart_data_service is None:
        _smart_data_service = SmartDataService()
    return _smart_data_service
