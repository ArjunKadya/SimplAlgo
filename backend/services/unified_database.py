"""
Unified Database Service for Personal Trading Platform
Consolidates all SQLite databases into a single, well-structured database
"""

import sqlite3
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from pathlib import Path
from contextlib import asynccontextmanager
import json
import pandas as pd
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DatabaseConfig:
    """Database configuration"""
    db_path: str = "db/unified_trading.db"
    backup_enabled: bool = True
    backup_interval_hours: int = 24
    max_connections: int = 20
    pragma_settings: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.pragma_settings is None:
            self.pragma_settings = {
                'journal_mode': 'WAL',  # Better concurrency
                'synchronous': 'NORMAL',  # Balanced safety/performance
                'cache_size': -64000,  # 64MB cache
                'temp_store': 'MEMORY',
                'mmap_size': 268435456,  # 256MB memory mapping
            }


class UnifiedTradingDatabase:
    """
    Unified database service for personal algorithmic trading
    Consolidates historical data, signals, smart data, and trading logs
    """
    
    def __init__(self, config: Optional[DatabaseConfig] = None):
        self.config = config or DatabaseConfig()
        self.db_path = Path(self.config.db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        
        # Connection pool for async operations
        self._connection_pool = []
        self._pool_size = 0
        self._max_pool_size = self.config.max_connections
        
        self._initialize_database()
        
    def _initialize_database(self):
        """Initialize the unified database with optimized schema"""
        logger.info(f"Initializing unified trading database at {self.db_path}")
        
        with sqlite3.connect(self.db_path) as conn:
            # Apply performance optimizations
            for pragma, value in (self.config.pragma_settings or {}).items():
                conn.execute(f"PRAGMA {pragma} = {value}")
            
            # Create comprehensive schema
            self._create_historical_data_tables(conn)
            self._create_signal_tables(conn)
            self._create_trading_tables(conn)
            self._create_strategy_tables(conn)
            self._create_risk_management_tables(conn)
            self._create_analytics_tables(conn)
            
            logger.info("Unified database schema created successfully")
    
    def _create_historical_data_tables(self, conn: sqlite3.Connection):
        """Create historical data tables"""
        
        # Main historical data table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS historical_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                instrument_token INTEGER NOT NULL,
                symbol TEXT NOT NULL,
                exchange TEXT NOT NULL,
                interval TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume INTEGER NOT NULL,
                oi INTEGER DEFAULT 0,
                data_source TEXT DEFAULT 'api',
                quality_score REAL DEFAULT 1.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(instrument_token, interval, timestamp)
            )
        """)
        
        # Instruments metadata
        conn.execute("""
            CREATE TABLE IF NOT EXISTS instruments (
                instrument_token INTEGER PRIMARY KEY,
                tradingsymbol TEXT NOT NULL,
                name TEXT,
                exchange TEXT NOT NULL,
                segment TEXT,
                instrument_type TEXT,
                lot_size INTEGER DEFAULT 1,
                tick_size REAL DEFAULT 0.05,
                expiry DATE,
                strike REAL,
                is_active BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for performance
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_historical_symbol_interval_time 
            ON historical_data(symbol, interval, timestamp DESC)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_historical_token_time 
            ON historical_data(instrument_token, timestamp DESC)
        """)
    
    def _create_signal_tables(self, conn: sqlite3.Connection):
        """Create signal and strategy tables"""
        
        # Trading signals
        conn.execute("""
            CREATE TABLE IF NOT EXISTS trading_signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                signal_id TEXT UNIQUE NOT NULL,
                strategy_name TEXT NOT NULL,
                symbol TEXT NOT NULL,
                instrument_token INTEGER,
                signal_type TEXT NOT NULL,  -- BUY, SELL, HOLD
                strength REAL NOT NULL,     -- 0.0 to 1.0
                confidence REAL NOT NULL,   -- 0.0 to 1.0
                entry_price REAL,
                target_price REAL,
                stop_loss REAL,
                quantity INTEGER,
                metadata TEXT,              -- JSON metadata
                is_active BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                expires_at DATETIME,
                executed_at DATETIME,
                execution_price REAL
            )
        """)
        
        # Strategy performance tracking
        conn.execute("""
            CREATE TABLE IF NOT EXISTS strategy_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                strategy_name TEXT NOT NULL,
                date DATE NOT NULL,
                total_signals INTEGER DEFAULT 0,
                executed_signals INTEGER DEFAULT 0,
                winning_trades INTEGER DEFAULT 0,
                losing_trades INTEGER DEFAULT 0,
                total_pnl REAL DEFAULT 0.0,
                max_drawdown REAL DEFAULT 0.0,
                sharpe_ratio REAL DEFAULT 0.0,
                win_rate REAL DEFAULT 0.0,
                metadata TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(strategy_name, date)
            )
        """)
    
    def _create_trading_tables(self, conn: sqlite3.Connection):
        """Create trading and order management tables"""
        
        # Trading orders
        conn.execute("""
            CREATE TABLE IF NOT EXISTS trading_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT UNIQUE,
                parent_order_id TEXT,
                strategy_name TEXT,
                symbol TEXT NOT NULL,
                instrument_token INTEGER,
                exchange TEXT NOT NULL,
                transaction_type TEXT NOT NULL,  -- BUY, SELL
                order_type TEXT NOT NULL,        -- MARKET, LIMIT, SL, SL-M
                product TEXT NOT NULL,           -- MIS, CNC, NRML
                quantity INTEGER NOT NULL,
                price REAL,
                trigger_price REAL,
                disclosed_quantity INTEGER DEFAULT 0,
                validity TEXT DEFAULT 'DAY',
                status TEXT DEFAULT 'PENDING',   -- PENDING, OPEN, COMPLETE, CANCELLED, REJECTED
                filled_quantity INTEGER DEFAULT 0,
                average_price REAL DEFAULT 0.0,
                pending_quantity INTEGER,
                order_timestamp DATETIME,
                exchange_timestamp DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Portfolio positions
        conn.execute("""
            CREATE TABLE IF NOT EXISTS portfolio_positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                instrument_token INTEGER,
                product TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                overnight_quantity INTEGER DEFAULT 0,
                t1_quantity INTEGER DEFAULT 0,
                average_price REAL NOT NULL,
                last_price REAL,
                pnl REAL DEFAULT 0.0,
                unrealised REAL DEFAULT 0.0,
                realised REAL DEFAULT 0.0,
                buy_quantity INTEGER DEFAULT 0,
                buy_price REAL DEFAULT 0.0,
                buy_value REAL DEFAULT 0.0,
                sell_quantity INTEGER DEFAULT 0,
                sell_price REAL DEFAULT 0.0,
                sell_value REAL DEFAULT 0.0,
                day_buy_quantity INTEGER DEFAULT 0,
                day_buy_price REAL DEFAULT 0.0,
                day_buy_value REAL DEFAULT 0.0,
                day_sell_quantity INTEGER DEFAULT 0,
                day_sell_price REAL DEFAULT 0.0,
                day_sell_value REAL DEFAULT 0.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, product)
            )
        """)
    
    def _create_strategy_tables(self, conn: sqlite3.Connection):
        """Create strategy configuration and backtesting tables"""
        
        # Strategy configurations
        conn.execute("""
            CREATE TABLE IF NOT EXISTS strategy_configs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                strategy_name TEXT UNIQUE NOT NULL,
                strategy_type TEXT NOT NULL,
                parameters TEXT NOT NULL,        -- JSON parameters
                is_active BOOLEAN DEFAULT 1,
                risk_parameters TEXT,            -- JSON risk settings
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_run_at DATETIME
            )
        """)
        
        # Backtesting results
        conn.execute("""
            CREATE TABLE IF NOT EXISTS backtest_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                backtest_id TEXT UNIQUE NOT NULL,
                strategy_name TEXT NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                initial_capital REAL NOT NULL,
                final_capital REAL NOT NULL,
                total_return REAL NOT NULL,
                annualized_return REAL,
                max_drawdown REAL,
                sharpe_ratio REAL,
                sortino_ratio REAL,
                calmar_ratio REAL,
                total_trades INTEGER,
                winning_trades INTEGER,
                losing_trades INTEGER,
                win_rate REAL,
                profit_factor REAL,
                parameters TEXT,                 -- JSON strategy parameters
                detailed_results TEXT,           -- JSON detailed results
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
    
    def _create_risk_management_tables(self, conn: sqlite3.Connection):
        """Create risk management and monitoring tables"""
        
        # Risk metrics tracking
        conn.execute("""
            CREATE TABLE IF NOT EXISTS risk_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                total_exposure REAL DEFAULT 0.0,
                max_position_size REAL DEFAULT 0.0,
                portfolio_var REAL DEFAULT 0.0,     -- Value at Risk
                portfolio_cvar REAL DEFAULT 0.0,    -- Conditional VaR
                concentration_risk REAL DEFAULT 0.0,
                leverage_ratio REAL DEFAULT 0.0,
                daily_pnl REAL DEFAULT 0.0,
                unrealized_pnl REAL DEFAULT 0.0,
                margin_used REAL DEFAULT 0.0,
                margin_available REAL DEFAULT 0.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(date)
            )
        """)
        
        # Alert logs
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alert_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,            -- INFO, WARNING, ERROR, CRITICAL
                message TEXT NOT NULL,
                strategy_name TEXT,
                symbol TEXT,
                metadata TEXT,                      -- JSON additional data
                is_acknowledged BOOLEAN DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
    
    def _create_analytics_tables(self, conn: sqlite3.Connection):
        """Create analytics and reporting tables"""
        
        # Daily performance summary
        conn.execute("""
            CREATE TABLE IF NOT EXISTS daily_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE UNIQUE NOT NULL,
                opening_balance REAL NOT NULL,
                closing_balance REAL NOT NULL,
                daily_pnl REAL NOT NULL,
                realized_pnl REAL DEFAULT 0.0,
                unrealized_pnl REAL DEFAULT 0.0,
                total_trades INTEGER DEFAULT 0,
                winning_trades INTEGER DEFAULT 0,
                largest_win REAL DEFAULT 0.0,
                largest_loss REAL DEFAULT 0.0,
                fees_paid REAL DEFAULT 0.0,
                taxes_paid REAL DEFAULT 0.0,
                net_pnl REAL DEFAULT 0.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Market regime data
        conn.execute("""
            CREATE TABLE IF NOT EXISTS market_regimes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                symbol TEXT NOT NULL,
                regime_type TEXT NOT NULL,          -- BULL, BEAR, SIDEWAYS, VOLATILE
                confidence REAL NOT NULL,
                volatility REAL,
                trend_strength REAL,
                momentum REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(date, symbol)
            )
        """)

    # Connection pool management
    async def get_connection(self) -> sqlite3.Connection:
        """Get a database connection from the pool"""
        if self._connection_pool:
            return self._connection_pool.pop()
        
        if self._pool_size < self._max_pool_size:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enable dict-like access
            
            # Apply pragma settings
            for pragma, value in (self.config.pragma_settings or {}).items():
                conn.execute(f"PRAGMA {pragma} = {value}")
            
            self._pool_size += 1
            return conn
        
        # Wait for connection to become available
        await asyncio.sleep(0.01)
        return await self.get_connection()
    
    def return_connection(self, conn: sqlite3.Connection):
        """Return a connection to the pool"""
        if len(self._connection_pool) < self._max_pool_size:
            self._connection_pool.append(conn)
        else:
            conn.close()
            self._pool_size -= 1

    @asynccontextmanager
    async def get_db_connection(self):
        """Async context manager for database connections"""
        conn = await self.get_connection()
        try:
            yield conn
        finally:
            self.return_connection(conn)

    # Data access methods
    async def store_historical_data(self, data: List[Dict[str, Any]], replace_existing: bool = False):
        """Store historical data efficiently"""
        async with self.get_db_connection() as conn:
            if replace_existing:
                # Clear existing data for the same instrument/interval
                if data:
                    sample = data[0]
                    conn.execute("""
                        DELETE FROM historical_data 
                        WHERE instrument_token = ? AND interval = ?
                    """, (sample['instrument_token'], sample['interval']))
            
            # Insert new data
            insert_query = """
                INSERT OR REPLACE INTO historical_data 
                (instrument_token, symbol, exchange, interval, timestamp, 
                 open, high, low, close, volume, oi, data_source, quality_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            data_tuples = [
                (
                    item['instrument_token'], item['symbol'], item.get('exchange', 'NSE'),
                    item['interval'], item['timestamp'], item['open'], item['high'],
                    item['low'], item['close'], item['volume'], item.get('oi', 0),
                    item.get('data_source', 'api'), item.get('quality_score', 1.0)
                )
                for item in data
            ]
            
            conn.executemany(insert_query, data_tuples)
            conn.commit()
            
            logger.info(f"Stored {len(data)} historical data records")

    async def get_historical_data(
        self, 
        instrument_token: Optional[int] = None,
        symbol: Optional[str] = None,
        interval: str = "day",
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve historical data with flexible filtering"""
        
        query = "SELECT * FROM historical_data WHERE 1=1"
        params = []
        
        if instrument_token:
            query += " AND instrument_token = ?"
            params.append(instrument_token)
        
        if symbol:
            query += " AND symbol = ?"
            params.append(symbol)
        
        if interval:
            query += " AND interval = ?"
            params.append(interval)
        
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date)
        
        query += " ORDER BY timestamp DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        async with self.get_db_connection() as conn:
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    async def store_signal(self, signal_data: Dict[str, Any]):
        """Store a trading signal"""
        async with self.get_db_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO trading_signals 
                (signal_id, strategy_name, symbol, instrument_token, signal_type, 
                 strength, confidence, entry_price, target_price, stop_loss, 
                 quantity, metadata, expires_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                signal_data['signal_id'], signal_data['strategy_name'], 
                signal_data['symbol'], signal_data.get('instrument_token'),
                signal_data['signal_type'], signal_data['strength'], 
                signal_data['confidence'], signal_data.get('entry_price'),
                signal_data.get('target_price'), signal_data.get('stop_loss'),
                signal_data.get('quantity'), json.dumps(signal_data.get('metadata', {})),
                signal_data.get('expires_at')
            ))
            conn.commit()

    async def get_active_signals(self, strategy_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get active trading signals"""
        query = """
            SELECT * FROM trading_signals 
            WHERE is_active = 1 AND executed_at IS NULL
            AND (expires_at IS NULL OR expires_at > datetime('now'))
        """
        params = []
        
        if strategy_name:
            query += " AND strategy_name = ?"
            params.append(strategy_name)
        
        query += " ORDER BY created_at DESC"
        
        async with self.get_db_connection() as conn:
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    async def get_database_stats(self) -> Dict[str, Any]:
        """Get comprehensive database statistics"""
        async with self.get_db_connection() as conn:
            stats = {}
            
            # Table row counts
            tables = ['historical_data', 'trading_signals', 'trading_orders', 
                     'portfolio_positions', 'strategy_configs', 'backtest_results']
            
            for table in tables:
                cursor = conn.execute(f"SELECT COUNT(*) as count FROM {table}")
                stats[f"{table}_count"] = cursor.fetchone()['count']
            
            # Database size
            cursor = conn.execute("PRAGMA page_count")
            page_count = cursor.fetchone()[0]
            cursor = conn.execute("PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            stats['database_size_mb'] = round((page_count * page_size) / (1024 * 1024), 2)
            
            # Latest data timestamps
            cursor = conn.execute("""
                SELECT MAX(timestamp) as latest_data 
                FROM historical_data
            """)
            result = cursor.fetchone()
            stats['latest_historical_data'] = result['latest_data'] if result['latest_data'] else None
            
            return stats

    def close(self):
        """Close all connections and cleanup"""
        while self._connection_pool:
            conn = self._connection_pool.pop()
            conn.close()
        self._pool_size = 0
        logger.info("Unified database connections closed")


# Global instance
unified_db = UnifiedTradingDatabase()
