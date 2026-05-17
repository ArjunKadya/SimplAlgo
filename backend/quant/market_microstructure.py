"""
Market Microstructure Analysis Module
Advanced order flow and market impact models using Kite WebSocket data

Available Kite Connect WebSocket Data Fields:
- instrument_token, last_price, volume, buy_quantity, sell_quantity
- ohlc (open, high, low, close), average_price, last_trade_time
- oi (open interest), oi_day_high, oi_day_low  
- market_depth: 5 levels bid/ask with quantity, price, orders
- All prices in paise (divide by 100), volumes as integers
"""

import asyncio
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from collections import deque, defaultdict
import logging
from dataclasses import dataclass, field
import json

logger = logging.getLogger(__name__)

@dataclass
class MarketDepthLevel:
    """Single level of market depth"""
    price: float
    quantity: int
    orders: int

@dataclass
class MarketDepth:
    """Full market depth snapshot"""
    bids: List[MarketDepthLevel] = field(default_factory=list)  # 5 levels
    asks: List[MarketDepthLevel] = field(default_factory=list)  # 5 levels
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class TickData:
    """Enhanced tick data structure from Kite WebSocket"""
    instrument_token: int
    last_price: float
    last_quantity: int
    average_price: float
    volume: int
    buy_quantity: int
    sell_quantity: int
    ohlc: Dict[str, float]  # open, high, low, close
    oi: int = 0
    oi_day_high: int = 0
    oi_day_low: int = 0
    depth: Optional[MarketDepth] = None
    timestamp: datetime = field(default_factory=datetime.now)
    exchange_timestamp: Optional[datetime] = None

class OrderBookImbalanceCalculator:
    """
    Calculate Order Book Imbalance (OBI) using Kite market depth data
    OBI = (bid_volume - ask_volume) / (bid_volume + ask_volume)
    """
    
    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.obi_history: Dict[int, deque] = defaultdict(lambda: deque(maxlen=max_history))
        self.depth_history: Dict[int, deque] = defaultdict(lambda: deque(maxlen=max_history))
        
    def calculate_obi(self, depth: MarketDepth, levels: int = 5) -> Dict[str, float]:
        """
        Calculate Order Book Imbalance at different depth levels
        
        Args:
            depth: Market depth data from Kite WebSocket
            levels: Number of depth levels to consider (1-5)
            
        Returns:
            Dict with OBI values for different levels and aggregated
        """
        result = {}
        
        for level in range(1, min(levels + 1, 6)):
            # Calculate volume at each level
            bid_volume = sum(bid.quantity for bid in depth.bids[:level])
            ask_volume = sum(ask.quantity for ask in depth.asks[:level])
            
            # OBI calculation
            total_volume = bid_volume + ask_volume
            if total_volume > 0:
                obi = (bid_volume - ask_volume) / total_volume
            else:
                obi = 0.0
                
            result[f'obi_l{level}'] = obi
            
        # Weighted OBI (closer levels have more weight)
        weights = np.array([0.4, 0.3, 0.15, 0.1, 0.05])  # L1 gets 40% weight
        weighted_volumes_bid = sum(
            depth.bids[i].quantity * weights[i] 
            for i in range(min(len(depth.bids), 5))
        )
        weighted_volumes_ask = sum(
            depth.asks[i].quantity * weights[i] 
            for i in range(min(len(depth.asks), 5))
        )
        
        total_weighted = weighted_volumes_bid + weighted_volumes_ask
        if total_weighted > 0:
            result['obi_weighted'] = (weighted_volumes_bid - weighted_volumes_ask) / total_weighted
        else:
            result['obi_weighted'] = 0.0
            
        # Store for trend analysis
        return result
    
    def calculate_obi_momentum(self, instrument_token: int, current_obi: float) -> Dict[str, float]:
        """Calculate OBI momentum and trend indicators"""
        history = self.obi_history[instrument_token]
        history.append(current_obi)
        
        if len(history) < 10:
            return {'obi_momentum': 0.0, 'obi_trend': 0.0}
            
        recent = list(history)[-10:]  # Last 10 readings
        older = list(history)[-20:-10] if len(history) >= 20 else recent
        
        momentum = np.mean(recent) - np.mean(older)
        trend = np.polyfit(range(len(recent)), recent, 1)[0]  # Linear trend slope
        
        return {
            'obi_momentum': momentum,
            'obi_trend': trend,
            'obi_volatility': np.std(recent)
        }

class VWAPCalculator:
    """
    Calculate Volume Weighted Average Price and deviations
    Uses Kite tick data: last_price, volume, average_price
    """
    
    def __init__(self, session_start_time: str = "09:15"):
        self.session_start = session_start_time
        self.price_volume_data: Dict[int, List[Tuple[float, int, datetime]]] = defaultdict(list)
        self.daily_vwap: Dict[int, float] = {}
        
    def update_vwap(self, tick: TickData) -> Dict[str, float]:
        """
        Update VWAP calculation with new tick data
        
        Args:
            tick: Enhanced tick data from Kite WebSocket
            
        Returns:
            Dict with VWAP values and deviations
        """
        token = tick.instrument_token
        
        # Reset daily data at session start
        if self._is_new_session(tick.timestamp):
            self.price_volume_data[token] = []
            
        # Add current tick
        self.price_volume_data[token].append((
            tick.last_price, 
            tick.last_quantity,  # Quantity of last trade
            tick.timestamp
        ))
        
        # Calculate current VWAP
        data = self.price_volume_data[token]
        if not data:
            return {'vwap': tick.last_price, 'vwap_deviation': 0.0}
            
        total_value = sum(price * qty for price, qty, _ in data)
        total_volume = sum(qty for _, qty, _ in data)
        
        if total_volume == 0:
            vwap = tick.last_price
        else:
            vwap = total_value / total_volume
            
        self.daily_vwap[token] = vwap
        
        # Calculate deviations
        current_deviation = (tick.last_price - vwap) / vwap * 100  # Percentage
        
        # Time-weighted VWAP (recent trades get more weight)
        time_weighted_vwap = self._calculate_time_weighted_vwap(token, tick.timestamp)
        
        return {
            'vwap': vwap,
            'vwap_deviation': current_deviation,
            'time_weighted_vwap': time_weighted_vwap,
            'vwap_trend': self._calculate_vwap_trend(token)
        }
        
    def _calculate_time_weighted_vwap(self, token: int, current_time: datetime) -> float:
        """Calculate VWAP with exponential time weighting"""
        data = self.price_volume_data[token]
        if len(data) < 2:
            return self.daily_vwap.get(token, 0.0)
            
        # Exponential decay: recent trades get higher weight
        decay_rate = 0.99  # Adjust for more/less emphasis on recent trades
        weighted_value = 0
        weighted_volume = 0
        
        for i, (price, qty, timestamp) in enumerate(reversed(data)):
            weight = decay_rate ** i
            weighted_value += price * qty * weight
            weighted_volume += qty * weight
            
        return weighted_value / weighted_volume if weighted_volume > 0 else 0.0
        
    def _calculate_vwap_trend(self, token: int) -> float:
        """Calculate VWAP trend over recent period"""
        data = self.price_volume_data[token]
        if len(data) < 20:
            return 0.0
            
        # Calculate VWAP for last 20 ticks vs previous 20 ticks
        recent_vwap = self._calculate_period_vwap(data[-20:])
        previous_vwap = self._calculate_period_vwap(data[-40:-20]) if len(data) >= 40 else recent_vwap
        
        return (recent_vwap - previous_vwap) / previous_vwap * 100 if previous_vwap > 0 else 0.0
        
    def _calculate_period_vwap(self, period_data: List[Tuple[float, int, datetime]]) -> float:
        """Calculate VWAP for a specific period"""
        if not period_data:
            return 0.0
            
        total_value = sum(price * qty for price, qty, _ in period_data)
        total_volume = sum(qty for _, qty, _ in period_data)
        
        return total_value / total_volume if total_volume > 0 else 0.0
        
    def _is_new_session(self, timestamp: datetime) -> bool:
        """Check if this is start of new trading session"""
        session_start = timestamp.replace(hour=9, minute=15, second=0, microsecond=0)
        return timestamp.time() == session_start.time()

class TradeImbalanceAnalyzer:
    """
    Analyze trade imbalance using tick data
    Distinguishes aggressive buys vs sells using price movement and volume
    """
    
    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.trade_history: Dict[int, deque] = defaultdict(lambda: deque(maxlen=max_history))
        self.last_tick: Dict[int, TickData] = {}
        
    def analyze_trade_imbalance(self, tick: TickData) -> Dict[str, Any]:
        """
        Analyze trade imbalance from tick data
        
        Uses price movement and volume to classify aggressive trades:
        - If price moved up with volume: Aggressive buy
        - If price moved down with volume: Aggressive sell
        - Use bid/ask comparison when available
        """
        token = tick.instrument_token
        
        if token not in self.last_tick:
            self.last_tick[token] = tick
            return self._default_imbalance_result()
            
        prev_tick = self.last_tick[token]
        self.last_tick[token] = tick
        
        # Determine trade direction
        trade_direction = self._classify_trade_direction(prev_tick, tick)
        
        # Store trade classification
        trade_record = {
            'direction': trade_direction,
            'volume': tick.last_quantity,
            'price': tick.last_price,
            'timestamp': tick.timestamp
        }
        
        self.trade_history[token].append(trade_record)
        
        # Calculate imbalance metrics
        return self._calculate_trade_imbalance_metrics(token)
        
    def _classify_trade_direction(self, prev_tick: TickData, current_tick: TickData) -> str:
        """
        Classify trade as aggressive buy, sell, or neutral
        
        Methods (in order of preference):
        1. Compare with bid/ask if available
        2. Use price movement + volume analysis
        3. Use tick test (price vs previous price)
        """
        current_price = current_tick.last_price
        
        # Method 1: Compare with bid/ask if market depth available
        if current_tick.depth and current_tick.depth.bids and current_tick.depth.asks:
            best_bid = current_tick.depth.bids[0].price
            best_ask = current_tick.depth.asks[0].price
            
            if current_price >= best_ask:
                return 'aggressive_buy'
            elif current_price <= best_bid:
                return 'aggressive_sell'
        
        # Method 2: Price movement analysis
        prev_price = prev_tick.last_price
        price_change = current_price - prev_price
        
        if abs(price_change) < 0.01:  # No significant price change
            return 'neutral'
        elif price_change > 0:
            return 'aggressive_buy'
        else:
            return 'aggressive_sell'
            
    def _calculate_trade_imbalance_metrics(self, token: int) -> Dict[str, Any]:
        """Calculate various trade imbalance metrics"""
        trades = list(self.trade_history[token])
        
        if len(trades) < 10:
            return self._default_imbalance_result()
            
        # Recent window analysis (last 50 trades)
        recent_trades = trades[-50:]
        
        buy_volume = sum(t['volume'] for t in recent_trades if t['direction'] == 'aggressive_buy')
        sell_volume = sum(t['volume'] for t in recent_trades if t['direction'] == 'aggressive_sell')
        neutral_volume = sum(t['volume'] for t in recent_trades if t['direction'] == 'neutral')
        
        total_directional_volume = buy_volume + sell_volume
        total_volume = buy_volume + sell_volume + neutral_volume
        
        # Trade imbalance ratio
        if total_directional_volume > 0:
            trade_imbalance = (buy_volume - sell_volume) / total_directional_volume
        else:
            trade_imbalance = 0.0
            
        # Buy/sell pressure
        buy_pressure = buy_volume / total_volume if total_volume > 0 else 0.0
        sell_pressure = sell_volume / total_volume if total_volume > 0 else 0.0
        
        # Trade count imbalance
        buy_count = len([t for t in recent_trades if t['direction'] == 'aggressive_buy'])
        sell_count = len([t for t in recent_trades if t['direction'] == 'aggressive_sell'])
        total_directional_count = buy_count + sell_count
        
        if total_directional_count > 0:
            count_imbalance = (buy_count - sell_count) / total_directional_count
        else:
            count_imbalance = 0.0
            
        return {
            'trade_imbalance': trade_imbalance,
            'buy_pressure': buy_pressure,
            'sell_pressure': sell_pressure,
            'count_imbalance': count_imbalance,
            'buy_volume': buy_volume,
            'sell_volume': sell_volume,
            'total_volume': total_volume,
            'aggressive_ratio': total_directional_volume / total_volume if total_volume > 0 else 0.0
        }
        
    def _default_imbalance_result(self) -> Dict[str, Any]:
        """Default result when insufficient data"""
        return {
            'trade_imbalance': 0.0,
            'buy_pressure': 0.0,
            'sell_pressure': 0.0,
            'count_imbalance': 0.0,
            'buy_volume': 0,
            'sell_volume': 0,
            'total_volume': 0,
            'aggressive_ratio': 0.0
        }

class MarketImpactEstimator:
    """
    Estimate market impact of large trades
    Uses order book depth and historical trade impact
    """
    
    def __init__(self):
        self.impact_history: Dict[int, List[Dict]] = defaultdict(list)
        self.order_flow_impact: Dict[int, deque] = defaultdict(lambda: deque(maxlen=100))
        
    def estimate_trade_impact(
        self, 
        tick: TickData, 
        trade_size: int, 
        trade_direction: str = 'buy'
    ) -> Dict[str, float]:
        """
        Estimate market impact of a trade given current market state
        
        Args:
            tick: Current market data
            trade_size: Size of proposed trade
            trade_direction: 'buy' or 'sell'
            
        Returns:
            Dict with impact estimates in basis points and absolute terms
        """
        if not tick.depth or not tick.depth.bids or not tick.depth.asks:
            return self._default_impact_estimate(tick.last_price)
            
        # Static impact based on order book depth
        static_impact = self._calculate_static_impact(tick.depth, trade_size, trade_direction)
        
        # Dynamic impact based on recent price movements
        dynamic_impact = self._calculate_dynamic_impact(tick, trade_size)
        
        # Historical impact model
        historical_impact = self._calculate_historical_impact(tick.instrument_token, trade_size)
        
        # Combined impact estimate
        combined_impact_bps = (static_impact + dynamic_impact + historical_impact) / 3
        combined_impact_price = tick.last_price * (combined_impact_bps / 10000)
        
        return {
            'static_impact_bps': static_impact,
            'dynamic_impact_bps': dynamic_impact,
            'historical_impact_bps': historical_impact,
            'combined_impact_bps': combined_impact_bps,
            'estimated_impact_price': combined_impact_price,
            'confidence': self._calculate_impact_confidence(tick)
        }
        
    def _calculate_static_impact(
        self, 
        depth: MarketDepth, 
        trade_size: int, 
        direction: str
    ) -> float:
        """Calculate impact based on current order book depth"""
        if direction == 'buy':
            levels = depth.asks
        else:
            levels = depth.bids
            
        if not levels:
            return 50.0  # Default 50 bps impact
            
        # Calculate how much of order book would be consumed
        remaining_size = trade_size
        total_cost = 0
        total_shares = 0
        
        for level in levels:
            if remaining_size <= 0:
                break
                
            shares_at_level = min(remaining_size, level.quantity)
            total_cost += shares_at_level * level.price
            total_shares += shares_at_level
            remaining_size -= shares_at_level
            
        if total_shares == 0:
            return 100.0  # High impact if no liquidity
            
        average_price = total_cost / total_shares
        reference_price = levels[0].price  # Best price
        
        impact_bps = abs(average_price - reference_price) / reference_price * 10000
        
        # Add penalty for unfilled portion
        if remaining_size > 0:
            unfilled_penalty = (remaining_size / trade_size) * 50  # 50 bps penalty per unfilled portion
            impact_bps += unfilled_penalty
            
        return min(impact_bps, 500.0)  # Cap at 500 bps
        
    def _calculate_dynamic_impact(self, tick: TickData, trade_size: int) -> float:
        """Calculate impact based on recent price volatility and volume"""
        token = tick.instrument_token
        
        # Use volume as liquidity proxy
        recent_avg_volume = tick.volume / max(1, (datetime.now() - datetime.now().replace(hour=9, minute=15)).seconds / 60)
        
        # Size relative to recent volume
        size_ratio = trade_size / max(recent_avg_volume, 1)
        
        # Base impact from size ratio
        base_impact = min(size_ratio * 10, 100)  # 10 bps per volume unit, max 100 bps
        
        # Volatility adjustment (use OHLC range as proxy)
        if tick.ohlc:
            daily_range = (tick.ohlc['high'] - tick.ohlc['low']) / tick.ohlc['open']
            volatility_multiplier = 1 + daily_range * 2  # More volatile = higher impact
            base_impact *= volatility_multiplier
            
        return min(base_impact, 200.0)  # Cap at 200 bps
        
    def _calculate_historical_impact(self, token: int, trade_size: int) -> float:
        """Calculate impact based on historical patterns"""
        history = self.impact_history.get(token, [])
        
        if len(history) < 10:
            return 25.0  # Default 25 bps
            
        # Find similar-sized trades in history
        similar_trades = [
            h for h in history 
            if 0.8 <= h['size'] / trade_size <= 1.2  # Within 20% of trade size
        ]
        
        if similar_trades:
            avg_impact = np.mean([t['impact_bps'] for t in similar_trades])
            return min(avg_impact, 300.0)
        else:
            # Use regression on size vs impact
            sizes = [h['size'] for h in history]
            impacts = [h['impact_bps'] for h in history]
            
            if len(sizes) > 5:
                # Simple linear regression
                correlation = np.corrcoef(sizes, impacts)[0, 1]
                if abs(correlation) > 0.3:  # Reasonable correlation
                    slope = np.polyfit(sizes, impacts, 1)[0]
                    predicted_impact = slope * trade_size + np.mean(impacts)
                    return min(max(predicted_impact, 5.0), 300.0)
                    
        return 25.0  # Default fallback
        
    def _calculate_impact_confidence(self, tick: TickData) -> float:
        """Calculate confidence level of impact estimate"""
        confidence = 0.5  # Base confidence
        
        # Increase confidence based on data quality
        if tick.depth and len(tick.depth.bids) >= 3 and len(tick.depth.asks) >= 3:
            confidence += 0.2
            
        if tick.volume > 1000:  # Reasonable volume
            confidence += 0.2
            
        if tick.last_quantity > 0:  # Recent trade activity
            confidence += 0.1
            
        return min(confidence, 1.0)
        
    def _default_impact_estimate(self, price: float) -> Dict[str, float]:
        """Default impact estimate when insufficient data"""
        return {
            'static_impact_bps': 50.0,
            'dynamic_impact_bps': 25.0,
            'historical_impact_bps': 25.0,
            'combined_impact_bps': 33.3,
            'estimated_impact_price': price * 0.0033,
            'confidence': 0.3
        }

class MarketMicrostructureEngine:
    """
    Main engine that orchestrates all microstructure models
    Integrates with Kite WebSocket for real-time analysis
    """
    
    def __init__(self):
        self.obi_calculator = OrderBookImbalanceCalculator()
        self.vwap_calculator = VWAPCalculator()
        self.trade_analyzer = TradeImbalanceAnalyzer()
        self.impact_estimator = MarketImpactEstimator()
        
        self.latest_analysis: Dict[int, Dict] = {}
        self.analysis_history: Dict[int, deque] = defaultdict(lambda: deque(maxlen=1000))
        
    async def process_tick(self, tick_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process incoming tick data from Kite WebSocket
        
        Args:
            tick_data: Raw tick data from Kite WebSocket
            
        Returns:
            Comprehensive microstructure analysis
        """
        try:
            # Convert raw tick to structured format
            tick = self._parse_kite_tick(tick_data)
            
            # Run all analyses
            analysis_result = {}
            
            # 1. Order Book Imbalance
            if tick.depth:
                obi_result = self.obi_calculator.calculate_obi(tick.depth)
                obi_momentum = self.obi_calculator.calculate_obi_momentum(
                    tick.instrument_token, 
                    obi_result.get('obi_weighted', 0.0)
                )
                analysis_result.update({**obi_result, **obi_momentum})
            
            # 2. VWAP Analysis
            vwap_result = self.vwap_calculator.update_vwap(tick)
            analysis_result.update(vwap_result)
            
            # 3. Trade Imbalance
            trade_result = self.trade_analyzer.analyze_trade_imbalance(tick)
            analysis_result.update(trade_result)
            
            # 4. Market Impact (for standard trade sizes)
            for size in [100, 500, 1000]:  # Standard lot sizes
                impact_buy = self.impact_estimator.estimate_trade_impact(tick, size, 'buy')
                impact_sell = self.impact_estimator.estimate_trade_impact(tick, size, 'sell')
                
                analysis_result[f'impact_buy_{size}lots'] = impact_buy['combined_impact_bps']
                analysis_result[f'impact_sell_{size}lots'] = impact_sell['combined_impact_bps']
            
            # 5. Generate composite signals
            composite_signals = self._generate_composite_signals(analysis_result)
            analysis_result.update(composite_signals)
            
            # Store results
            analysis_result['timestamp'] = tick.timestamp.isoformat()
            analysis_result['instrument_token'] = tick.instrument_token
            
            self.latest_analysis[tick.instrument_token] = analysis_result
            self.analysis_history[tick.instrument_token].append(analysis_result)
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error processing tick for microstructure analysis: {e}")
            return {}
            
    def _parse_kite_tick(self, tick_data: Dict[str, Any]) -> TickData:
        """Parse raw Kite WebSocket tick data into structured format"""
        # Handle different tick data formats from Kite
        
        # Basic fields (always available)
        tick = TickData(
            instrument_token=tick_data.get('instrument_token', 0),
            last_price=tick_data.get('last_price', 0.0) / 100,  # Convert from paise
            last_quantity=tick_data.get('last_quantity', 0),
            average_price=tick_data.get('average_price', 0.0) / 100,
            volume=tick_data.get('volume', 0),
            buy_quantity=tick_data.get('buy_quantity', 0),
            sell_quantity=tick_data.get('sell_quantity', 0),
            ohlc={
                'open': tick_data.get('ohlc', {}).get('open', 0.0) / 100,
                'high': tick_data.get('ohlc', {}).get('high', 0.0) / 100,
                'low': tick_data.get('ohlc', {}).get('low', 0.0) / 100,
                'close': tick_data.get('ohlc', {}).get('close', 0.0) / 100,
            },
            oi=tick_data.get('oi', 0),
            oi_day_high=tick_data.get('oi_day_high', 0),
            oi_day_low=tick_data.get('oi_day_low', 0)
        )
        
        # Parse market depth if available (full mode)
        if 'depth' in tick_data and tick_data['depth']:
            depth_data = tick_data['depth']
            
            bids = []
            asks = []
            
            # Kite provides 5 levels each of bid/ask
            for i in range(5):
                if f'buy_{i}' in depth_data:
                    bid_level = MarketDepthLevel(
                        price=depth_data[f'buy_{i}']['price'] / 100,
                        quantity=depth_data[f'buy_{i}']['quantity'],
                        orders=depth_data[f'buy_{i}'].get('orders', 0)
                    )
                    bids.append(bid_level)
                    
                if f'sell_{i}' in depth_data:
                    ask_level = MarketDepthLevel(
                        price=depth_data[f'sell_{i}']['price'] / 100,
                        quantity=depth_data[f'sell_{i}']['quantity'],
                        orders=depth_data[f'sell_{i}'].get('orders', 0)
                    )
                    asks.append(ask_level)
                    
            tick.depth = MarketDepth(bids=bids, asks=asks)
            
        return tick
        
    def _generate_composite_signals(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate composite trading signals from microstructure analysis"""
        signals = {}
        
        # Overall liquidity signal
        obi_weighted = analysis.get('obi_weighted', 0.0)
        trade_imbalance = analysis.get('trade_imbalance', 0.0)
        buy_pressure = analysis.get('buy_pressure', 0.0)
        
        # Liquidity pressure signal (-1 to 1)
        liquidity_pressure = (obi_weighted + trade_imbalance + (buy_pressure - 0.5) * 2) / 3
        signals['liquidity_pressure'] = max(-1, min(1, liquidity_pressure))
        
        # Price momentum vs VWAP
        vwap_deviation = analysis.get('vwap_deviation', 0.0)
        vwap_trend = analysis.get('vwap_trend', 0.0)
        
        # VWAP momentum signal
        vwap_momentum = (vwap_deviation / 100 + vwap_trend / 100) / 2
        signals['vwap_momentum'] = max(-1, min(1, vwap_momentum))
        
        # Market impact warning
        avg_impact = (
            analysis.get('impact_buy_500lots', 50) + 
            analysis.get('impact_sell_500lots', 50)
        ) / 2
        
        if avg_impact > 100:
            signals['high_impact_warning'] = True
            signals['impact_level'] = 'high'
        elif avg_impact > 50:
            signals['impact_level'] = 'medium'
        else:
            signals['impact_level'] = 'low'
            
        # Overall microstructure signal
        overall_signal = (liquidity_pressure + vwap_momentum) / 2
        signals['microstructure_signal'] = overall_signal
        
        if overall_signal > 0.3:
            signals['microstructure_bias'] = 'bullish'
        elif overall_signal < -0.3:
            signals['microstructure_bias'] = 'bearish'
        else:
            signals['microstructure_bias'] = 'neutral'
            
        return signals
        
    def get_latest_analysis(self, instrument_token: int) -> Dict[str, Any]:
        """Get latest microstructure analysis for instrument"""
        return self.latest_analysis.get(instrument_token, {})
        
    def get_analysis_summary(self, instrument_token: int, periods: int = 10) -> Dict[str, Any]:
        """Get aggregated analysis over recent periods"""
        history = list(self.analysis_history[instrument_token])[-periods:]
        
        if not history:
            return {}
            
        # Aggregate key metrics
        summary = {
            'avg_obi_weighted': np.mean([h.get('obi_weighted', 0) for h in history]),
            'avg_trade_imbalance': np.mean([h.get('trade_imbalance', 0) for h in history]),
            'avg_vwap_deviation': np.mean([h.get('vwap_deviation', 0) for h in history]),
            'avg_buy_pressure': np.mean([h.get('buy_pressure', 0) for h in history]),
            'consistency_score': self._calculate_consistency_score(history),
            'trend_strength': self._calculate_trend_strength(history),
            'periods_analyzed': len(history)
        }
        
        return summary
        
    def _calculate_consistency_score(self, history: List[Dict]) -> float:
        """Calculate how consistent the signals are"""
        if len(history) < 3:
            return 0.0
            
        signals = [h.get('microstructure_signal', 0) for h in history]
        
        # Consistency = 1 - normalized standard deviation
        if np.mean(signals) == 0:
            return 0.0
            
        consistency = 1 - (np.std(signals) / abs(np.mean(signals)))
        return max(0, min(1, consistency))
        
    def _calculate_trend_strength(self, history: List[Dict]) -> float:
        """Calculate trend strength of microstructure signals"""
        if len(history) < 5:
            return 0.0
            
        signals = [h.get('microstructure_signal', 0) for h in history]
        
        # Linear regression slope as trend strength
        x = np.arange(len(signals))
        slope = np.polyfit(x, signals, 1)[0]
        
        # Normalize slope to [-1, 1] range
        return max(-1, min(1, slope * len(signals)))

# Example usage and integration
if __name__ == "__main__":
    # Initialize the microstructure engine
    engine = MarketMicrostructureEngine()
    
    # Example tick data (as would come from Kite WebSocket)
    sample_tick = {
        'instrument_token': 256265,  # NIFTY
        'last_price': 2450000,  # In paise (24500.00)
        'last_quantity': 75,
        'average_price': 2449500,
        'volume': 1500000,
        'buy_quantity': 750000,
        'sell_quantity': 750000,
        'ohlc': {
            'open': 2449000,
            'high': 2451000,
            'low': 2448000,
            'close': 2449500
        },
        'oi': 50000,
        'depth': {
            'buy_0': {'price': 2449950, 'quantity': 150, 'orders': 5},
            'buy_1': {'price': 2449900, 'quantity': 225, 'orders': 8},
            'buy_2': {'price': 2449850, 'quantity': 300, 'orders': 12},
            'buy_3': {'price': 2449800, 'quantity': 175, 'orders': 6},
            'buy_4': {'price': 2449750, 'quantity': 200, 'orders': 7},
            'sell_0': {'price': 2450000, 'quantity': 175, 'orders': 6},
            'sell_1': {'price': 2450050, 'quantity': 250, 'orders': 9},
            'sell_2': {'price': 2450100, 'quantity': 325, 'orders': 11},
            'sell_3': {'price': 2450150, 'quantity': 200, 'orders': 8},
            'sell_4': {'price': 2450200, 'quantity': 275, 'orders': 10},
        }
    }
    
    # Process the tick
    result = asyncio.run(engine.process_tick(sample_tick))
    
    print("Microstructure Analysis Result:")
    print(json.dumps(result, indent=2, default=str))
