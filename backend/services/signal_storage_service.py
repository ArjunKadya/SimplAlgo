"""
Signal Storage Service - Comprehensive signal persistence following hybrid architecture pattern
Stores all types of trading signals with historical tracking and analytics
"""

import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from pathlib import Path
import pandas as pd
import numpy as np

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def serialize_for_json(obj):
    """Convert pandas/numpy objects to JSON-serializable types"""
    if isinstance(obj, pd.Timestamp):
        return obj.isoformat()
    elif isinstance(obj, (np.integer, int)):
        return int(obj)
    elif isinstance(obj, (np.floating, float)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: serialize_for_json(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [serialize_for_json(item) for item in obj]
    elif hasattr(obj, 'item'):  # numpy scalars
        return obj.item()
    elif hasattr(obj, 'isoformat'):  # datetime-like objects
        return obj.isoformat()
    return obj

@dataclass
class OrderFlowSignal:
    """Order Flow Signal structure"""
    id: str
    instrument_token: int
    symbol: str
    signal_type: str  # BUY, SELL, NEUTRAL
    pattern: str
    description: str
    strength: str  # WEAK, MODERATE, STRONG
    price: float
    confidence: int
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    volume: Optional[int] = None
    context: Optional[str] = None
    timestamp: Optional[datetime] = None
    expires_at: Optional[datetime] = None

@dataclass 
class MicrostructureSignal:
    """Market Microstructure Signal structure"""
    id: str
    instrument_token: int
    symbol: str
    liquidity_pressure: float
    vwap_momentum: float
    trade_imbalance: float
    obi_weighted: float
    signal_strength: float
    bias: str  # bullish, bearish, neutral
    confidence: float
    interpretation: str
    alerts: List[str]
    timestamp: Optional[datetime] = None

@dataclass
class AISignal:
    """AI/ML Signal structure"""
    id: str
    symbol: str
    strategy: str
    action: str  # BUY, SELL, HOLD
    confidence: float
    entry_price: float
    target_price: float
    stop_loss: float
    risk_reward_ratio: float
    probability_score: float
    signal_strength: str  # WEAK, MODERATE, STRONG, VERY_STRONG
    timeframe: str
    ai_reasoning: str
    technical_indicators: Dict[str, Any]
    market_context: Dict[str, Any]
    timestamp: Optional[datetime] = None
    expires_at: Optional[datetime] = None

@dataclass
class StrategySignal:
    """Strategy Signal structure"""
    id: str
    strategy_name: str
    symbol: str
    signal_type: str
    confidence: float
    price: float
    metadata: Dict[str, Any]
    is_actionable: bool
    timestamp: Optional[datetime] = None

@dataclass
class SignalAnalytics:
    """Signal Performance Analytics"""
    id: str
    signal_id: str
    strategy: str
    symbol: str
    entry_price: float
    exit_price: Optional[float] = None
    pnl: Optional[float] = None
    accuracy: Optional[float] = None
    duration_minutes: Optional[int] = None
    status: str = "ACTIVE"  # ACTIVE, CLOSED, EXPIRED
    created_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None

class SignalStorageService:
    """Comprehensive signal storage service following smart_data_service pattern"""
    
    def __init__(self, db_path: str = "db/unified_trading.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self.logger = logger
        self._init_database()
    
    def _init_database(self):
        """Initialize all signal storage tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("PRAGMA foreign_keys = ON")
                
                # Order Flow Signals Table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS order_flow_signals (
                        id TEXT PRIMARY KEY,
                        instrument_token INTEGER NOT NULL,
                        symbol TEXT NOT NULL,
                        signal_type TEXT NOT NULL,
                        pattern TEXT NOT NULL,
                        description TEXT,
                        strength TEXT,
                        price REAL NOT NULL,
                        confidence INTEGER,
                        target_price REAL,
                        stop_loss REAL,
                        volume INTEGER,
                        context TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        expires_at DATETIME,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Microstructure Signals Table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS microstructure_signals (
                        id TEXT PRIMARY KEY,
                        instrument_token INTEGER NOT NULL,
                        symbol TEXT NOT NULL,
                        liquidity_pressure REAL,
                        vwap_momentum REAL,
                        trade_imbalance REAL,
                        obi_weighted REAL,
                        signal_strength REAL,
                        bias TEXT,
                        confidence REAL,
                        interpretation TEXT,
                        alerts TEXT,  -- JSON string
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # AI/ML Signals Table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS ai_signals (
                        id TEXT PRIMARY KEY,
                        symbol TEXT NOT NULL,
                        strategy TEXT NOT NULL,
                        action TEXT NOT NULL,
                        confidence REAL,
                        entry_price REAL,
                        target_price REAL,
                        stop_loss REAL,
                        risk_reward_ratio REAL,
                        probability_score REAL,
                        signal_strength TEXT,
                        timeframe TEXT,
                        ai_reasoning TEXT,
                        technical_indicators TEXT,  -- JSON string
                        market_context TEXT,  -- JSON string
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        expires_at DATETIME,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Strategy Signals Table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS strategy_signals (
                        id TEXT PRIMARY KEY,
                        strategy_name TEXT NOT NULL,
                        symbol TEXT NOT NULL,
                        signal_type TEXT NOT NULL,
                        confidence REAL,
                        price REAL,
                        metadata TEXT,  -- JSON string
                        is_actionable BOOLEAN,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Signal Analytics Table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS signal_analytics (
                        id TEXT PRIMARY KEY,
                        signal_id TEXT NOT NULL,
                        strategy TEXT NOT NULL,
                        symbol TEXT NOT NULL,
                        entry_price REAL,
                        exit_price REAL,
                        pnl REAL,
                        accuracy REAL,
                        duration_minutes INTEGER,
                        status TEXT DEFAULT 'ACTIVE',
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        closed_at DATETIME
                    )
                """)
                
                # Create indexes for performance
                indexes = [
                    "CREATE INDEX IF NOT EXISTS idx_orderflow_symbol_time ON order_flow_signals(symbol, timestamp DESC)",
                    "CREATE INDEX IF NOT EXISTS idx_orderflow_instrument_time ON order_flow_signals(instrument_token, timestamp DESC)",
                    "CREATE INDEX IF NOT EXISTS idx_microstructure_symbol_time ON microstructure_signals(symbol, timestamp DESC)",
                    "CREATE INDEX IF NOT EXISTS idx_microstructure_instrument_time ON microstructure_signals(instrument_token, timestamp DESC)",
                    "CREATE INDEX IF NOT EXISTS idx_ai_signals_symbol_time ON ai_signals(symbol, timestamp DESC)",
                    "CREATE INDEX IF NOT EXISTS idx_ai_signals_strategy ON ai_signals(strategy, timestamp DESC)",
                    "CREATE INDEX IF NOT EXISTS idx_strategy_signals_name_time ON strategy_signals(strategy_name, timestamp DESC)",
                    "CREATE INDEX IF NOT EXISTS idx_analytics_signal_id ON signal_analytics(signal_id)",
                    "CREATE INDEX IF NOT EXISTS idx_analytics_strategy_time ON signal_analytics(strategy, created_at DESC)"
                ]
                
                for index in indexes:
                    conn.execute(index)
                
                conn.commit()
                self.logger.info("Signal storage database initialized successfully")
                
        except Exception as e:
            self.logger.error(f"Database initialization error: {e}")
            raise
    
    # Order Flow Signal Methods
    def store_order_flow_signal(self, signal: OrderFlowSignal) -> bool:
        """Store order flow signal"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                signal_dict = asdict(signal)
                if signal_dict['timestamp']:
                    signal_dict['timestamp'] = signal_dict['timestamp'].isoformat()
                if signal_dict['expires_at']:
                    signal_dict['expires_at'] = signal_dict['expires_at'].isoformat()
                
                conn.execute("""
                    INSERT OR REPLACE INTO order_flow_signals 
                    (id, instrument_token, symbol, signal_type, pattern, description, 
                     strength, price, confidence, target_price, stop_loss, volume, 
                     context, timestamp, expires_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    signal_dict['id'], signal_dict['instrument_token'], signal_dict['symbol'],
                    signal_dict['signal_type'], signal_dict['pattern'], signal_dict['description'],
                    signal_dict['strength'], signal_dict['price'], signal_dict['confidence'],
                    signal_dict['target_price'], signal_dict['stop_loss'], signal_dict['volume'],
                    signal_dict['context'], signal_dict['timestamp'], signal_dict['expires_at']
                ))
                conn.commit()
                return True
        except Exception as e:
            self.logger.error(f"Error storing order flow signal: {e}")
            return False
    
    def get_order_flow_signals(self, symbol: Optional[str] = None, instrument_token: Optional[int] = None, 
                              limit: int = 100) -> List[Dict[str, Any]]:
        """Get order flow signals with optional filtering"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                query = "SELECT * FROM order_flow_signals"
                params = []
                
                if symbol:
                    query += " WHERE symbol = ?"
                    params.append(symbol)
                elif instrument_token:
                    query += " WHERE instrument_token = ?"
                    params.append(instrument_token)
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor = conn.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            self.logger.error(f"Error getting order flow signals: {e}")
            return []
    
    # Microstructure Signal Methods
    def store_microstructure_signal(self, signal: MicrostructureSignal) -> bool:
        """Store microstructure signal"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                signal_dict = asdict(signal)
                if signal_dict['timestamp']:
                    signal_dict['timestamp'] = signal_dict['timestamp'].isoformat()
                signal_dict['alerts'] = json.dumps(signal_dict['alerts'])
                
                conn.execute("""
                    INSERT OR REPLACE INTO microstructure_signals 
                    (id, instrument_token, symbol, liquidity_pressure, vwap_momentum,
                     trade_imbalance, obi_weighted, signal_strength, bias, confidence,
                     interpretation, alerts, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    signal_dict['id'], signal_dict['instrument_token'], signal_dict['symbol'],
                    signal_dict['liquidity_pressure'], signal_dict['vwap_momentum'],
                    signal_dict['trade_imbalance'], signal_dict['obi_weighted'],
                    signal_dict['signal_strength'], signal_dict['bias'], signal_dict['confidence'],
                    signal_dict['interpretation'], signal_dict['alerts'], signal_dict['timestamp']
                ))
                conn.commit()
                return True
        except Exception as e:
            self.logger.error(f"Error storing microstructure signal: {e}")
            return False
    
    def get_microstructure_signals(self, symbol: Optional[str] = None, instrument_token: Optional[int] = None,
                                  limit: int = 100) -> List[Dict[str, Any]]:
        """Get microstructure signals with optional filtering"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                query = "SELECT * FROM microstructure_signals"
                params = []
                
                if symbol:
                    query += " WHERE symbol = ?"
                    params.append(symbol)
                elif instrument_token:
                    query += " WHERE instrument_token = ?"
                    params.append(instrument_token)
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor = conn.execute(query, params)
                results = []
                for row in cursor.fetchall():
                    result = dict(row)
                    result['alerts'] = json.loads(result['alerts'] or '[]')
                    results.append(result)
                return results
        except Exception as e:
            self.logger.error(f"Error getting microstructure signals: {e}")
            return []
    
    # AI Signal Methods
    def store_ai_signal(self, signal: AISignal) -> bool:
        """Store AI/ML signal"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                signal_dict = asdict(signal)
                if signal_dict['timestamp']:
                    signal_dict['timestamp'] = signal_dict['timestamp'].isoformat()
                if signal_dict['expires_at']:
                    signal_dict['expires_at'] = signal_dict['expires_at'].isoformat()
                
                # Serialize complex objects to handle pandas/numpy objects
                serialized_indicators = serialize_for_json(signal_dict['technical_indicators'])
                serialized_context = serialize_for_json(signal_dict['market_context'])
                
                signal_dict['technical_indicators'] = json.dumps(serialized_indicators)
                signal_dict['market_context'] = json.dumps(serialized_context)
                
                conn.execute("""
                    INSERT OR REPLACE INTO ai_signals 
                    (id, symbol, strategy, action, confidence, entry_price, target_price,
                     stop_loss, risk_reward_ratio, probability_score, signal_strength,
                     timeframe, ai_reasoning, technical_indicators, market_context,
                     timestamp, expires_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    signal_dict['id'], signal_dict['symbol'], signal_dict['strategy'],
                    signal_dict['action'], signal_dict['confidence'], signal_dict['entry_price'],
                    signal_dict['target_price'], signal_dict['stop_loss'], signal_dict['risk_reward_ratio'],
                    signal_dict['probability_score'], signal_dict['signal_strength'], signal_dict['timeframe'],
                    signal_dict['ai_reasoning'], signal_dict['technical_indicators'], signal_dict['market_context'],
                    signal_dict['timestamp'], signal_dict['expires_at']
                ))
                conn.commit()
                return True
        except Exception as e:
            self.logger.error(f"Error storing AI signal: {e}")
            return False
    
    def get_ai_signals(self, symbol: Optional[str] = None, strategy: Optional[str] = None, 
                       limit: int = 100) -> List[Dict[str, Any]]:
        """Get AI signals with optional filtering"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                query = "SELECT * FROM ai_signals"
                params = []
                conditions = []
                
                if symbol:
                    conditions.append("symbol = ?")
                    params.append(symbol)
                if strategy:
                    conditions.append("strategy = ?")
                    params.append(strategy)
                
                if conditions:
                    query += " WHERE " + " AND ".join(conditions)
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor = conn.execute(query, params)
                results = []
                for row in cursor.fetchall():
                    result = dict(row)
                    result['technical_indicators'] = json.loads(result['technical_indicators'] or '{}')
                    result['market_context'] = json.loads(result['market_context'] or '{}')
                    results.append(result)
                return results
        except Exception as e:
            self.logger.error(f"Error getting AI signals: {e}")
            return []
    
    # Strategy Signal Methods
    def store_strategy_signal(self, signal: StrategySignal) -> bool:
        """Store strategy signal"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                signal_dict = asdict(signal)
                if signal_dict['timestamp']:
                    signal_dict['timestamp'] = signal_dict['timestamp'].isoformat()
                
                # Serialize metadata to handle pandas/numpy objects
                serialized_metadata = serialize_for_json(signal_dict['metadata'])
                signal_dict['metadata'] = json.dumps(serialized_metadata)
                
                conn.execute("""
                    INSERT OR REPLACE INTO strategy_signals 
                    (id, strategy_name, symbol, signal_type, confidence, price,
                     metadata, is_actionable, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    signal_dict['id'], signal_dict['strategy_name'], signal_dict['symbol'],
                    signal_dict['signal_type'], signal_dict['confidence'], signal_dict['price'],
                    signal_dict['metadata'], signal_dict['is_actionable'], signal_dict['timestamp']
                ))
                conn.commit()
                return True
        except Exception as e:
            self.logger.error(f"Error storing strategy signal: {e}")
            return False
    
    def get_strategy_signals(self, strategy_name: Optional[str] = None, symbol: Optional[str] = None,
                           limit: int = 100) -> List[Dict[str, Any]]:
        """Get strategy signals with optional filtering"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                query = "SELECT * FROM strategy_signals"
                params = []
                conditions = []
                
                if strategy_name:
                    conditions.append("strategy_name = ?")
                    params.append(strategy_name)
                if symbol:
                    conditions.append("symbol = ?")
                    params.append(symbol)
                
                if conditions:
                    query += " WHERE " + " AND ".join(conditions)
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor = conn.execute(query, params)
                results = []
                for row in cursor.fetchall():
                    result = dict(row)
                    result['metadata'] = json.loads(result['metadata'] or '{}')
                    results.append(result)
                return results
        except Exception as e:
            self.logger.error(f"Error getting strategy signals: {e}")
            return []
    
    # Analytics Methods
    def store_signal_analytics(self, analytics: SignalAnalytics) -> bool:
        """Store signal performance analytics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                analytics_dict = asdict(analytics)
                if analytics_dict['created_at']:
                    analytics_dict['created_at'] = analytics_dict['created_at'].isoformat()
                if analytics_dict['closed_at']:
                    analytics_dict['closed_at'] = analytics_dict['closed_at'].isoformat()
                
                conn.execute("""
                    INSERT OR REPLACE INTO signal_analytics 
                    (id, signal_id, strategy, symbol, entry_price, exit_price,
                     pnl, accuracy, duration_minutes, status, created_at, closed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    analytics_dict['id'], analytics_dict['signal_id'], analytics_dict['strategy'],
                    analytics_dict['symbol'], analytics_dict['entry_price'], analytics_dict['exit_price'],
                    analytics_dict['pnl'], analytics_dict['accuracy'], analytics_dict['duration_minutes'],
                    analytics_dict['status'], analytics_dict['created_at'], analytics_dict['closed_at']
                ))
                conn.commit()
                return True
        except Exception as e:
            self.logger.error(f"Error storing signal analytics: {e}")
            return False
    
    def get_signal_analytics(self, strategy: Optional[str] = None, symbol: Optional[str] = None,
                           limit: int = 100) -> List[Dict[str, Any]]:
        """Get signal analytics with optional filtering"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                query = "SELECT * FROM signal_analytics"
                params = []
                conditions = []
                
                if strategy:
                    conditions.append("strategy = ?")
                    params.append(strategy)
                if symbol:
                    conditions.append("symbol = ?")
                    params.append(symbol)
                
                if conditions:
                    query += " WHERE " + " AND ".join(conditions)
                
                query += " ORDER BY created_at DESC LIMIT ?"
                params.append(limit)
                
                cursor = conn.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            self.logger.error(f"Error getting signal analytics: {e}")
            return []
    
    # Utility Methods
    def cleanup_expired_signals(self) -> int:
        """Remove expired signals and return count of removed signals"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                now = datetime.now().isoformat()
                
                # Clean expired order flow signals
                cursor = conn.execute("""
                    DELETE FROM order_flow_signals 
                    WHERE expires_at IS NOT NULL AND expires_at < ?
                """, (now,))
                of_count = cursor.rowcount
                
                # Clean expired AI signals  
                cursor = conn.execute("""
                    DELETE FROM ai_signals 
                    WHERE expires_at IS NOT NULL AND expires_at < ?
                """, (now,))
                ai_count = cursor.rowcount
                
                conn.commit()
                total_cleaned = of_count + ai_count
                
                if total_cleaned > 0:
                    self.logger.info(f"Cleaned {total_cleaned} expired signals")
                
                return total_cleaned
        except Exception as e:
            self.logger.error(f"Error cleaning expired signals: {e}")
            return 0
    
    def get_signal_summary(self) -> Dict[str, Any]:
        """Get summary statistics of all signals"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                summary = {}
                
                # Count signals by type
                tables = ['order_flow_signals', 'microstructure_signals', 'ai_signals', 'strategy_signals']
                for table in tables:
                    cursor = conn.execute(f"SELECT COUNT(*) FROM {table}")
                    summary[table] = cursor.fetchone()[0]
                
                # Recent activity (last 24 hours)
                recent_time = (datetime.now() - timedelta(hours=24)).isoformat()
                for table in tables:
                    cursor = conn.execute(f"SELECT COUNT(*) FROM {table} WHERE created_at > ?", (recent_time,))
                    summary[f"{table}_recent"] = cursor.fetchone()[0]
                
                return summary
        except Exception as e:
            self.logger.error(f"Error getting signal summary: {e}")
            return {}

# Global instance
signal_storage = SignalStorageService()
