"""
Real-time Market Data Handler for NIFTY/BANKNIFTY F&O

Integrates with Zerodha Kite API for live data and implements
advanced data processing for quantitative analysis.
"""

import asyncio
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Callable, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging
from kiteconnect import KiteConnect, KiteTicker
import redis
import json
from enum import Enum


class InstrumentType(Enum):
    """F&O Instrument Types"""
    INDEX_FUTURE = "FUTIDX"
    INDEX_OPTION = "OPTIDX"


class OptionType(Enum):
    """Option Types"""
    CALL = "CE"
    PUT = "PE"


@dataclass
class IndexContract:
    """Index F&O Contract Definition"""
    symbol: str  # NIFTY, BANKNIFTY
    instrument_type: InstrumentType
    expiry: datetime
    strike: Optional[float] = None
    option_type: Optional[OptionType] = None
    lot_size: int = 50
    tick_size: float = 0.05
    
    @property
    def trading_symbol(self) -> str:
        """Generate Zerodha trading symbol"""
        if self.instrument_type == InstrumentType.INDEX_FUTURE:
            return f"{self.symbol}{self.expiry.strftime('%y%m%d')}FUT"
        else:
            strike_str = f"{int(self.strike):05d}"
            return f"{self.symbol}{self.expiry.strftime('%y%m%d')}{strike_str}{self.option_type.value}"


@dataclass
class MarketTick:
    """Real-time market tick data"""
    instrument_token: int
    timestamp: datetime
    last_price: float
    volume: int
    bid: float
    ask: float
    bid_qty: int
    ask_qty: int
    oi: int
    oi_change: int
    
    @property
    def spread(self) -> float:
        """Bid-Ask Spread"""
        return self.ask - self.bid
    
    @property
    def mid_price(self) -> float:
        """Mid price"""
        return (self.bid + self.ask) / 2


@dataclass
class OptionChain:
    """Complete option chain for an expiry"""
    underlying: str
    expiry: datetime
    spot_price: float
    calls: Dict[float, MarketTick] = field(default_factory=dict)
    puts: Dict[float, MarketTick] = field(default_factory=dict)
    
    def get_atm_strike(self) -> float:
        """Get At-The-Money strike"""
        available_strikes = list(self.calls.keys())
        return min(available_strikes, key=lambda x: abs(x - self.spot_price))
    
    def get_ivs(self) -> Dict[str, Dict[float, float]]:
        """Calculate implied volatilities for all strikes"""
        # Placeholder for IV calculation
        return {"calls": {}, "puts": {}}


class MarketDataManager:
    """
    Real-time market data management with caching and preprocessing
    """
    
    def __init__(self, kite: KiteConnect, redis_client: redis.Redis):
        self.kite = kite
        self.redis = redis_client
        self.ticker: Optional[KiteTicker] = None
        self.subscribed_tokens: set = set()
        self.tick_callbacks: List[Callable] = []
        self.data_cache: Dict[int, List[MarketTick]] = {}
        self.logger = logging.getLogger(__name__)
        
        # Index specifications
        self.index_specs = {
            "NIFTY": {"lot_size": 50, "tick_size": 0.05},
            "BANKNIFTY": {"lot_size": 25, "tick_size": 0.05}
        }
    
    async def initialize(self):
        """Initialize market data connections"""
        try:
            # Initialize KiteTicker
            self.ticker = KiteTicker(
                api_key=self.kite.api_key,
                access_token=self.kite.access_token
            )
            
            # Set up event handlers
            self.ticker.on_ticks = self._on_ticks
            self.ticker.on_connect = self._on_connect
            self.ticker.on_close = self._on_close
            self.ticker.on_error = self._on_error
            
            self.logger.info("Market data manager initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize market data: {e}")
            raise
    
    def subscribe_index_fno(self, symbol: str, expiry: datetime, strikes: List[float] = None):
        """
        Subscribe to index F&O instruments
        
        Args:
            symbol: NIFTY or BANKNIFTY
            expiry: Contract expiry date
            strikes: List of strikes to subscribe (default: ATM ±10)
        """
        try:
            # Get instrument tokens for futures
            future_token = self._get_instrument_token(symbol, InstrumentType.INDEX_FUTURE, expiry)
            if future_token:
                self.subscribed_tokens.add(future_token)
            
            # Subscribe to options if strikes provided
            if strikes:
                for strike in strikes:
                    # Call options
                    call_token = self._get_instrument_token(
                        symbol, InstrumentType.INDEX_OPTION, expiry, strike, OptionType.CALL
                    )
                    if call_token:
                        self.subscribed_tokens.add(call_token)
                    
                    # Put options
                    put_token = self._get_instrument_token(
                        symbol, InstrumentType.INDEX_OPTION, expiry, strike, OptionType.PUT
                    )
                    if put_token:
                        self.subscribed_tokens.add(put_token)
            
            # Subscribe to ticker
            if self.ticker and self.subscribed_tokens:
                self.ticker.subscribe(list(self.subscribed_tokens))
                self.ticker.set_mode(self.ticker.MODE_FULL, list(self.subscribed_tokens))
                
        except Exception as e:
            self.logger.error(f"Failed to subscribe to {symbol} F&O: {e}")
    
    def _get_instrument_token(self, symbol: str, instrument_type: InstrumentType, 
                            expiry: datetime, strike: float = None, 
                            option_type: OptionType = None) -> Optional[int]:
        """Get instrument token from Zerodha instruments list"""
        try:
            # This would typically query the instruments CSV from Zerodha
            # For now, returning placeholder
            return hash(f"{symbol}{expiry}{strike}{option_type}") % 1000000
        except:
            return None
    
    def _on_ticks(self, ws, ticks):
        """Handle incoming market ticks"""
        for tick_data in ticks:
            try:
                market_tick = MarketTick(
                    instrument_token=tick_data['instrument_token'],
                    timestamp=datetime.now(),
                    last_price=tick_data['last_price'],
                    volume=tick_data.get('volume', 0),
                    bid=tick_data.get('depth', {}).get('buy', [{}])[0].get('price', 0),
                    ask=tick_data.get('depth', {}).get('sell', [{}])[0].get('price', 0),
                    bid_qty=tick_data.get('depth', {}).get('buy', [{}])[0].get('quantity', 0),
                    ask_qty=tick_data.get('depth', {}).get('sell', [{}])[0].get('quantity', 0),
                    oi=tick_data.get('oi', 0),
                    oi_change=tick_data.get('oi_day_high', 0) - tick_data.get('oi_day_low', 0)
                )
                
                # Cache the tick
                if market_tick.instrument_token not in self.data_cache:
                    self.data_cache[market_tick.instrument_token] = []
                self.data_cache[market_tick.instrument_token].append(market_tick)
                
                # Keep only last 1000 ticks per instrument
                if len(self.data_cache[market_tick.instrument_token]) > 1000:
                    self.data_cache[market_tick.instrument_token] = \
                        self.data_cache[market_tick.instrument_token][-1000:]
                
                # Cache in Redis
                self._cache_tick_data(market_tick)
                
                # Notify callbacks
                for callback in self.tick_callbacks:
                    try:
                        callback(market_tick)
                    except Exception as e:
                        self.logger.error(f"Tick callback error: {e}")
                        
            except Exception as e:
                self.logger.error(f"Error processing tick: {e}")
    
    def _cache_tick_data(self, tick: MarketTick):
        """Cache tick data in Redis for persistence"""
        try:
            key = f"tick:{tick.instrument_token}:{tick.timestamp.strftime('%Y%m%d')}"
            tick_data = {
                'timestamp': tick.timestamp.isoformat(),
                'last_price': tick.last_price,
                'volume': tick.volume,
                'bid': tick.bid,
                'ask': tick.ask,
                'oi': tick.oi
            }
            self.redis.lpush(key, json.dumps(tick_data))
            self.redis.expire(key, 86400)  # Expire after 1 day
        except Exception as e:
            self.logger.error(f"Failed to cache tick data: {e}")
    
    def get_historical_data(self, symbol: str, timeframe: str = "1minute", 
                          days: int = 30) -> pd.DataFrame:
        """
        Get historical OHLCV data for backtesting
        
        Args:
            symbol: Index symbol (NIFTY/BANKNIFTY)
            timeframe: Data timeframe (1minute, 5minute, 15minute, etc.)
            days: Number of days to fetch
        """
        try:
            from_date = datetime.now() - timedelta(days=days)
            to_date = datetime.now()
            
            # Get instrument token for the index
            instrument_token = self._get_index_token(symbol)
            
            # Fetch historical data from Kite
            historical_data = self.kite.historical_data(
                instrument_token=instrument_token,
                from_date=from_date,
                to_date=to_date,
                interval=timeframe
            )
            
            # Convert to DataFrame
            df = pd.DataFrame(historical_data)
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Failed to fetch historical data: {e}")
            return pd.DataFrame()
    
    def _get_index_token(self, symbol: str) -> int:
        """Get instrument token for index (spot)"""
        index_tokens = {
            "NIFTY": 256265,  # NIFTY 50 index token
            "BANKNIFTY": 260105  # BANK NIFTY index token
        }
        return index_tokens.get(symbol, 256265)
    
    def get_option_chain(self, symbol: str, expiry: datetime) -> OptionChain:
        """Get complete option chain for given expiry"""
        try:
            # Get current spot price
            spot_price = self.get_current_price(symbol)
            
            option_chain = OptionChain(
                underlying=symbol,
                expiry=expiry,
                spot_price=spot_price
            )
            
            # Get strikes around ATM
            atm_strike = round(spot_price / 50) * 50  # Round to nearest 50
            strikes = [atm_strike + i * 50 for i in range(-10, 11)]
            
            for strike in strikes:
                # Get call and put ticks if available
                for token in self.subscribed_tokens:
                    if token in self.data_cache and self.data_cache[token]:
                        latest_tick = self.data_cache[token][-1]
                        # Determine if this is call or put based on token mapping
                        # This would require proper instrument mapping
                        pass
            
            return option_chain
            
        except Exception as e:
            self.logger.error(f"Failed to get option chain: {e}")
            return OptionChain(symbol, expiry, 0)
    
    def get_current_price(self, symbol: str) -> float:
        """Get current spot price of index"""
        try:
            token = self._get_index_token(symbol)
            if token in self.data_cache and self.data_cache[token]:
                return self.data_cache[token][-1].last_price
            return 0.0
        except:
            return 0.0
    
    def add_tick_callback(self, callback: Callable[[MarketTick], None]):
        """Add callback function for tick processing"""
        self.tick_callbacks.append(callback)
    
    def start_streaming(self):
        """Start real-time data streaming"""
        if self.ticker:
            self.ticker.connect()
    
    def stop_streaming(self):
        """Stop real-time data streaming"""
        if self.ticker:
            self.ticker.close()
    
    def _on_connect(self, ws, response):
        """WebSocket connection callback"""
        self.logger.info("Market data WebSocket connected")
    
    def _on_close(self, ws, code, reason):
        """WebSocket close callback"""
        self.logger.warning(f"Market data WebSocket closed: {code} - {reason}")
    
    def _on_error(self, ws, code, reason):
        """WebSocket error callback"""
        self.logger.error(f"Market data WebSocket error: {code} - {reason}")


class DataProcessor:
    """
    Advanced data processing for quantitative analysis
    """
    
    @staticmethod
    def calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """Calculate comprehensive technical indicators"""
        result = df.copy()
        
        # Moving averages
        for period in [5, 10, 20, 50]:
            result[f'sma_{period}'] = df['close'].rolling(period).mean()
            result[f'ema_{period}'] = df['close'].ewm(span=period).mean()
        
        # Volatility measures
        result['atr'] = DataProcessor._calculate_atr(df)
        result['volatility_20'] = df['close'].rolling(20).std()
        
        # Momentum indicators
        result['rsi'] = DataProcessor._calculate_rsi(df['close'])
        result['macd'], result['macd_signal'] = DataProcessor._calculate_macd(df['close'])
        
        # Volume indicators
        result['volume_sma'] = df['volume'].rolling(20).mean()
        result['volume_ratio'] = df['volume'] / result['volume_sma']
        
        return result
    
    @staticmethod
    def _calculate_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Average True Range"""
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        return true_range.rolling(period).mean()
    
    @staticmethod
    def _calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    @staticmethod
    def _calculate_macd(prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series]:
        """MACD indicator"""
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        macd = ema_fast - ema_slow
        macd_signal = macd.ewm(span=signal).mean()
        return macd, macd_signal
