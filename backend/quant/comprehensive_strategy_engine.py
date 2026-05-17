"""
Comprehensive Strategy Integration Module
Integrates all quantitative strategies with proper signal storage and Kelly position sizing
"""

import asyncio
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from backend.quant.advanced_models import Alpha158FactorLibrary
from backend.quant.pairs_trading import EnhancedPairsTrading
from backend.quant.kelly_position_sizing import KellyPositionSizer
from backend.quant.lstm_model import LSTMForecaster
from backend.quant.transformer_model import TransformerForecaster
from backend.quant.options_flow_analysis import OptionsFlowAnalyzer
from backend.quant.volatility_surface_arbitrage import VolSurfaceArbitrage
from backend.quant.sentiment_analysis import SentimentAnalyzer
from backend.quant.gamma_scalping import GammaScalper
from backend.quant.cross_asset_momentum import CrossAssetMomentum
from backend.quant.master_signal_generator import MasterSignalGenerator, MasterSignal
from backend.services.signal_storage_service import SignalStorageService, StrategySignal

logger = logging.getLogger(__name__)

class ComprehensiveStrategyEngine:
    """Integrates all quantitative strategies with advanced features"""
    
    def __init__(self, signal_storage: SignalStorageService):
        self.signal_storage = signal_storage
        
        # Initialize all strategy modules
        self.alpha158 = Alpha158FactorLibrary()
        self.pairs_trading = EnhancedPairsTrading()
        self.kelly_sizer = KellyPositionSizer()
        self.lstm_model = LSTMForecaster()
        self.transformer_model = TransformerForecaster()
        self.options_analyzer = OptionsFlowAnalyzer()
        self.vol_arbitrage = VolSurfaceArbitrage()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.gamma_scalper = GammaScalper()
        self.momentum_analyzer = CrossAssetMomentum()
        
        # Master Signal Generator for cognitive load reduction
        self.master_signal_generator = MasterSignalGenerator()
        
        # Strategy weights for signal combination
        self.strategy_weights = {
            'alpha158': 0.20,
            'pairs_trading': 0.20,
            'lstm': 0.15,
            'transformer': 0.15,
            'options_flow': 0.10,
            'vol_arbitrage': 0.05,
            'sentiment': 0.05,
            'gamma_scalping': 0.05,
            'momentum': 0.05
        }
        
    async def generate_comprehensive_signals(self, market_data: Dict[str, pd.DataFrame]) -> List[Dict[str, Any]]:
        """Generate signals from all strategies and combine them"""
        all_signals = []
        
        try:
            # 1. Alpha158 Signals (using existing method structure)
            if 'equity_data' in market_data:
                try:
                    alpha_factors = self.alpha158.calculate_all_factors(market_data['equity_data'])
                    for symbol in alpha_factors.columns:
                        if alpha_factors[symbol].iloc[-1] > 0.1:  # Simple threshold
                            all_signals.append({
                                'type': 'ALPHA158_SIGNAL',
                                'symbol': symbol,
                                'strategy': 'alpha158',
                                'weight': self.strategy_weights['alpha158'],
                                'strength': min(alpha_factors[symbol].iloc[-1], 1.0),
                                'confidence': min(alpha_factors[symbol].iloc[-1] * 2, 1.0),
                                'price': market_data['equity_data']['close'].iloc[-1] if 'close' in market_data['equity_data'] else 0,
                                'signal': 'BUY' if alpha_factors[symbol].iloc[-1] > 0 else 'SELL',
                                'timestamp': pd.Timestamp.now()
                            })
                except Exception as e:
                    logger.warning(f"Alpha158 error: {e}")
                
            # 2. Pairs Trading Signals
            if 'equity_data' in market_data:
                try:
                    pairs_signals = self.pairs_trading.generate_signals(market_data['equity_data'])
                    for signal in pairs_signals:
                        signal['strategy'] = 'pairs_trading'
                        signal['weight'] = self.strategy_weights['pairs_trading']
                    all_signals.extend(pairs_signals)
                except Exception as e:
                    logger.warning(f"Pairs trading error: {e}")
                
            # 3. Options Flow Signals
            if 'options_data' in market_data:
                try:
                    options_signals = self.options_analyzer.detect_unusual_activity(market_data['options_data'])
                    for signal in options_signals:
                        signal['strategy'] = 'options_flow'
                        signal['weight'] = self.strategy_weights['options_flow']
                        signal['strength'] = 0.8  # Default strength
                    all_signals.extend(options_signals)
                except Exception as e:
                    logger.warning(f"Options flow error: {e}")
                
            # 4. Volatility Surface Arbitrage
            if 'vol_surface_data' in market_data:
                try:
                    vol_signals = self.vol_arbitrage.detect_arbitrage(market_data['vol_surface_data'])
                    for signal in vol_signals:
                        signal['strategy'] = 'vol_arbitrage'
                        signal['weight'] = self.strategy_weights['vol_arbitrage']
                        signal['strength'] = 0.7  # Default strength
                    all_signals.extend(vol_signals)
                except Exception as e:
                    logger.warning(f"Vol arbitrage error: {e}")
                
            # 5. Gamma Scalping Signals
            if 'options_data' in market_data:
                try:
                    gamma_signals = self.gamma_scalper.generate_signals(market_data['options_data'])
                    for signal in gamma_signals:
                        signal['strategy'] = 'gamma_scalping'
                        signal['weight'] = self.strategy_weights['gamma_scalping']
                        signal['strength'] = 0.6  # Default strength
                    all_signals.extend(gamma_signals)
                except Exception as e:
                    logger.warning(f"Gamma scalping error: {e}")
                
            # 6. Cross-Asset Momentum
            if 'multi_asset_data' in market_data:
                try:
                    momentum_signals = self.momentum_analyzer.detect_momentum(market_data['multi_asset_data'])
                    for signal in momentum_signals:
                        signal['strategy'] = 'momentum'
                        signal['weight'] = self.strategy_weights['momentum']
                        signal['strength'] = min(abs(signal.get('momentum', 0)) * 10, 1.0)
                    all_signals.extend(momentum_signals)
                except Exception as e:
                    logger.warning(f"Momentum error: {e}")
                
            # Store all signals using the correct method
            for signal in all_signals:
                try:
                    strategy_signal = StrategySignal(
                        id=f"{signal.get('strategy', 'unknown')}_{signal.get('symbol', 'UNKNOWN')}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}",
                        strategy_name=signal.get('strategy', 'unknown'),
                        symbol=signal.get('symbol', 'UNKNOWN'),
                        signal_type=signal.get('type', 'UNKNOWN'),
                        confidence=signal.get('weight', 0.0),
                        price=0.0,  # Would be filled with actual price
                        is_actionable=True,
                        timestamp=signal.get('timestamp', pd.Timestamp.now()),
                        metadata=signal
                    )
                    self.signal_storage.store_strategy_signal(strategy_signal)
                except Exception as e:
                    logger.warning(f"Error storing signal: {e}")
                
        except Exception as e:
            logger.error(f"Error generating comprehensive signals: {str(e)}")
            
        return all_signals
    
    def combine_signals(self, signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Combine multiple signals into a composite signal with confidence scoring"""
        if not signals:
            return {}
            
        # Group signals by symbol
        symbol_signals = {}
        for signal in signals:
            symbol = signal.get('symbol', 'UNKNOWN')
            if symbol not in symbol_signals:
                symbol_signals[symbol] = []
            symbol_signals[symbol].append(signal)
        
        combined_signals = {}
        
        for symbol, sym_signals in symbol_signals.items():
            # Calculate weighted signal strength
            total_weight = sum(s.get('weight', 0) for s in sym_signals)
            if total_weight == 0:
                continue
                
            weighted_strength = sum(
                s.get('strength', 0) * s.get('weight', 0) 
                for s in sym_signals
            ) / total_weight
            
            # Calculate confidence based on signal agreement
            signal_directions = [s.get('signal', 'NEUTRAL') for s in sym_signals]
            agreement = max(signal_directions.count(d) for d in set(signal_directions)) / len(signal_directions)
            
            combined_signals[symbol] = {
                'symbol': symbol,
                'combined_strength': weighted_strength,
                'confidence': agreement,
                'num_signals': len(sym_signals),
                'strategies': [s.get('strategy') for s in sym_signals],
                'timestamp': max(s.get('timestamp', pd.Timestamp.now()) for s in sym_signals)
            }
        
        return combined_signals
    
    async def generate_master_signal(self, market_data: Dict[str, pd.DataFrame], 
                                   account_balance: float = 1000000) -> Optional[MasterSignal]:
        """
        Generate single master signal for cognitive load reduction
        
        Args:
            market_data: Market data for analysis
            account_balance: Available capital for position sizing
            
        Returns:
            MasterSignal with clear BUY/SELL/WAIT decision
        """
        try:
            # Generate all strategy signals
            all_signals = await self.generate_comprehensive_signals(market_data)
            
            if not all_signals:
                logger.info("No strategy signals generated")
                return None
            
            # Prepare market context data
            market_context_data = self._extract_market_context(market_data)
            
            # Generate master signal using the master signal generator
            master_signal = self.master_signal_generator.generate_master_signal(
                strategy_signals=all_signals,
                market_data=market_context_data,
                account_balance=account_balance
            )
            
            # Store master signal if actionable
            if master_signal and master_signal.action.value != 'WAIT':
                await self._store_master_signal(master_signal)
            
            return master_signal
            
        except Exception as e:
            logger.error(f"Error generating master signal: {str(e)}")
            return None
    
    def _extract_market_context(self, market_data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Extract market context indicators for master signal generation"""
        context = {}
        
        try:
            if 'equity_data' in market_data:
                data = market_data['equity_data']
                
                # Calculate volatility (20-period rolling std of returns)
                if 'close' in data.columns and len(data) > 20:
                    returns = data['close'].pct_change().dropna()
                    volatility = returns.rolling(20).std().iloc[-1] * np.sqrt(252)  # Annualized
                    context['volatility'] = float(volatility) if not pd.isna(volatility) else 0.02
                else:
                    context['volatility'] = 0.02
                
                # Calculate trend strength (using price vs moving averages)
                if 'close' in data.columns and len(data) > 50:
                    close = data['close'].iloc[-1]
                    sma_20 = data['close'].rolling(20).mean().iloc[-1]
                    sma_50 = data['close'].rolling(50).mean().iloc[-1]
                    
                    if not pd.isna(sma_20) and not pd.isna(sma_50):
                        # Trend strength based on price position relative to MAs
                        if close > sma_20 > sma_50:
                            context['trend_strength'] = 0.8  # Strong uptrend
                        elif close < sma_20 < sma_50:
                            context['trend_strength'] = 0.2  # Strong downtrend
                        else:
                            context['trend_strength'] = 0.5  # Neutral/choppy
                    else:
                        context['trend_strength'] = 0.5
                else:
                    context['trend_strength'] = 0.5
                
                # Calculate volume ratio (current vs average)
                if 'volume' in data.columns and len(data) > 20:
                    current_volume = data['volume'].iloc[-1]
                    avg_volume = data['volume'].rolling(20).mean().iloc[-1]
                    
                    if not pd.isna(avg_volume) and avg_volume > 0:
                        context['volume_ratio'] = float(current_volume / avg_volume)
                    else:
                        context['volume_ratio'] = 1.0
                else:
                    context['volume_ratio'] = 1.0
            else:
                # Default values if no equity data
                context = {
                    'volatility': 0.02,
                    'trend_strength': 0.5,
                    'volume_ratio': 1.0
                }
                
        except Exception as e:
            logger.warning(f"Error extracting market context: {e}")
            context = {
                'volatility': 0.02,
                'trend_strength': 0.5,
                'volume_ratio': 1.0
            }
        
        return context
    
    async def _store_master_signal(self, master_signal: MasterSignal):
        """Store master signal in database"""
        try:
            strategy_signal = StrategySignal(
                id=f"master_{master_signal.symbol}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}",
                strategy_name='master_signal_generator',
                symbol=master_signal.symbol,
                signal_type=f"MASTER_{master_signal.action.value}",
                confidence=master_signal.confidence,
                price=master_signal.target_price,
                is_actionable=master_signal.action.value != 'WAIT',
                timestamp=master_signal.timestamp,
                metadata={
                    'master_signal': True,
                    'action': master_signal.action.value,
                    'strength': master_signal.strength.value,
                    'position_size': master_signal.position_size,
                    'target_price': master_signal.target_price,
                    'stop_loss': master_signal.stop_loss,
                    'reasoning': master_signal.reasoning,
                    'timeframe': master_signal.timeframe,
                    'market_context': master_signal.market_context,
                    'risk_reward_ratio': master_signal.risk_reward_ratio,
                    'strategy_agreement': master_signal.strategy_agreement,
                    'expires_at': master_signal.expires_at.isoformat()
                }
            )
            self.signal_storage.store_strategy_signal(strategy_signal)
            logger.info(f"Stored master signal: {master_signal.action.value} for {master_signal.symbol}")
            
        except Exception as e:
            logger.error(f"Error storing master signal: {e}")

    def get_simplified_signal_summary(self, master_signal: Optional[MasterSignal]) -> Dict[str, Any]:
        """Get simplified signal summary for UI display with cognitive load reduction"""
        if not master_signal:
            return {
                "status": "NO_SIGNAL",
                "action": "WAIT",
                "message": "No clear signal available",
                "confidence": 0,
                "color": "gray"
            }
        
        # Traffic light color coding
        color_map = {
            "GREEN": "#22c55e",    # High confidence - Act immediately
            "YELLOW": "#eab308",   # Medium confidence - Monitor closely
            "RED": "#ef4444"       # Low confidence - Wait
        }
        
        # Action emoji mapping
        action_emoji_map = {
            "BUY": "📈",
            "SELL": "📉", 
            "STRONG_BUY": "🚀",
            "STRONG_SELL": "⬇️",
            "WAIT": "⏳"
        }
        
        return {
            "status": "SIGNAL_AVAILABLE",
            "action": master_signal.action.value,
            "action_emoji": action_emoji_map.get(master_signal.action.value, "⏳"),
            "confidence": int(master_signal.confidence * 100),
            "strength": master_signal.strength.value,
            "color": color_map.get(master_signal.strength.value, "#6b7280"),
            "symbol": master_signal.symbol,
            "position_size": f"₹{master_signal.position_size:,.0f}",
            "target_price": f"₹{master_signal.target_price:.2f}",
            "stop_loss": f"₹{master_signal.stop_loss:.2f}",
            "risk_reward": f"{master_signal.risk_reward_ratio:.1f}:1",
            "reasoning": master_signal.reasoning,
            "timeframe": master_signal.timeframe,
            "expires_in": self._calculate_expiry_minutes(master_signal.expires_at),
            "market_context": master_signal.market_context.replace('_', ' ').title()
        }
    
    def _calculate_expiry_minutes(self, expires_at: datetime) -> int:
        """Calculate minutes until signal expires"""
        try:
            remaining = expires_at - datetime.now()
            return max(0, int(remaining.total_seconds() / 60))
        except:
            return 0
    
    async def execute_comprehensive_strategy(self, market_data: Dict[str, pd.DataFrame], 
                                           account_balance: float = 1000000) -> Dict[str, Any]:
        """Execute the complete quantitative strategy pipeline"""
        try:
            # Generate all signals
            signals = await self.generate_comprehensive_signals(market_data)
            
            # Combine signals
            combined_signals = self.combine_signals(signals)
            
            # Apply Kelly position sizing
            position_recommendations = {}
            for symbol, signal_data in combined_signals.items():
                if signal_data['confidence'] > 0.6:  # Only trade high-confidence signals
                    kelly_info = self.kelly_sizer.get_position_size(
                        signal_strength=signal_data['combined_strength'],
                        account_balance=account_balance
                    )
                    position_recommendations[symbol] = kelly_info
            
            # Store combined analysis
            summary_signal = StrategySignal(
                id=f"comprehensive_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}",
                strategy_name='comprehensive_analysis',
                symbol='PORTFOLIO',
                signal_type='PORTFOLIO_ANALYSIS',
                confidence=1.0,
                price=0.0,
                is_actionable=False,
                timestamp=pd.Timestamp.now(),
                metadata={
                    'combined_signals': combined_signals,
                    'position_recommendations': position_recommendations,
                    'total_signals': len(signals),
                    'high_confidence_signals': len([s for s in combined_signals.values() if s['confidence'] > 0.6]),
                    'engine_version': '2.0', 
                    'account_balance': account_balance
                }
            )
            self.signal_storage.store_strategy_signal(summary_signal)
            
            return {
                'signals': signals,
                'combined_signals': combined_signals,
                'position_recommendations': position_recommendations,
                'execution_summary': {
                    'total_signals_generated': len(signals),
                    'symbols_analyzed': len(combined_signals),
                    'high_confidence_trades': len(position_recommendations),
                    'total_recommended_capital': sum(p['position_size'] for p in position_recommendations.values())
                }
            }
            
        except Exception as e:
            logger.error(f"Error executing comprehensive strategy: {str(e)}")
            return {'error': str(e)}
    
    def update_strategy_weights(self, new_weights: Dict[str, float]):
        """Update strategy weights based on performance"""
        self.strategy_weights.update(new_weights)
        logger.info(f"Updated strategy weights: {self.strategy_weights}")
    
    def get_strategy_performance(self) -> Dict[str, Any]:
        """Get performance metrics for each strategy"""
        # This would typically fetch historical performance data
        # For now, return basic structure
        return {
            'strategy_weights': self.strategy_weights,
            'kelly_analysis': self.kelly_sizer.analyze_trade_history(self.kelly_sizer.trade_history),
            'active_strategies': len([w for w in self.strategy_weights.values() if w > 0])
        }
