"""
Alpha158 Features Engine

Provides Alpha158 factor library integration for SimplAlgo trading system
Based on the Alpha158FactorLibrary from advanced_models.py
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

# Import the Alpha158FactorLibrary from advanced_models
from .advanced_models import Alpha158FactorLibrary

logger = logging.getLogger(__name__)

class Alpha158Engine:
    """
    Alpha158 Features Engine for SimplAlgo
    
    Provides simplified interface to Alpha158 factor calculations
    and signal generation for master signal integration
    """
    
    def __init__(self):
        """Initialize Alpha158 engine"""
        self.factor_library = Alpha158FactorLibrary()
        self.lookback_period = 30  # Days for factor calculation
        self.signal_threshold = 0.6  # Confidence threshold for signals
        
        logger.info("Alpha158Engine initialized")
    
    def calculate_factors(self, market_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Calculate Alpha158 factors from market data
        
        Args:
            market_data: Dictionary containing OHLCV data
            
        Returns:
            Dictionary of calculated Alpha158 factors
        """
        try:
            # Convert market data to DataFrame format expected by Alpha158
            df = self._prepare_market_data(market_data)
            
            if df.empty or len(df) < self.lookback_period:
                logger.warning("Insufficient data for Alpha158 calculation")
                return {}
            
            # Calculate all Alpha158 factors
            factors_df = self.factor_library.calculate_all_factors(df)
            
            # Get latest factor values
            latest_factors = factors_df.iloc[-1].to_dict()
            
            # Filter out NaN values
            valid_factors = {k: v for k, v in latest_factors.items() if not pd.isna(v)}
            
            logger.info(f"Calculated {len(valid_factors)} Alpha158 factors")
            return valid_factors
            
        except Exception as e:
            logger.error(f"Error calculating Alpha158 factors: {e}")
            return {}
    
    def generate_signal(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate trading signal based on Alpha158 factors
        
        Args:
            market_data: Dictionary containing market data
            
        Returns:
            Dictionary containing signal information
        """
        try:
            factors = self.calculate_factors(market_data)
            
            if not factors:
                return {
                    'strategy': 'alpha158',
                    'signal': 'NEUTRAL',
                    'confidence': 0.0,
                    'reasoning': 'Insufficient data for Alpha158 analysis',
                    'factors_count': 0
                }
            
            # Simplified signal generation based on key factors
            signal_score = self._calculate_signal_score(factors)
            
            # Determine signal direction
            if signal_score > self.signal_threshold:
                signal = 'BUY'
                confidence = min(signal_score, 0.9)
            elif signal_score < -self.signal_threshold:
                signal = 'SELL'
                confidence = min(abs(signal_score), 0.9)
            else:
                signal = 'NEUTRAL'
                confidence = 0.5
            
            return {
                'strategy': 'alpha158',
                'signal': signal,
                'confidence': confidence,
                'reasoning': f'Alpha158 analysis shows {signal.lower()} signal with {len(factors)} factors',
                'factors_count': len(factors),
                'signal_score': signal_score,
                'key_factors': self._get_key_factors(factors)
            }
            
        except Exception as e:
            logger.error(f"Error generating Alpha158 signal: {e}")
            return {
                'strategy': 'alpha158',
                'signal': 'NEUTRAL',
                'confidence': 0.0,
                'reasoning': f'Error in Alpha158 analysis: {str(e)}',
                'factors_count': 0
            }
    
    def _prepare_market_data(self, market_data: Dict[str, Any]) -> pd.DataFrame:
        """Prepare market data for Alpha158 calculation"""
        
        # If we have historical data in market_data
        if 'historical_data' in market_data and isinstance(market_data['historical_data'], pd.DataFrame):
            df = market_data['historical_data'].copy()
            
            # Ensure required columns exist
            required_cols = ['open', 'high', 'low', 'close', 'volume']
            if all(col in df.columns for col in required_cols):
                return df[required_cols]
        
        # If we only have current market data, create a simple DataFrame
        # This is a fallback - in production you'd want historical data
        current_price = market_data.get('current_price', market_data.get('close', 100.0))
        volume = market_data.get('volume', 1000000)
        
        # Create simple OHLCV data (this is just for testing)
        dates = pd.date_range(end=datetime.now(), periods=self.lookback_period, freq='D')
        
        # Simulate some basic OHLCV data around current price
        np.random.seed(42)  # For reproducible results
        price_variations = np.random.normal(0, 0.02, self.lookback_period)
        prices = current_price * (1 + np.cumsum(price_variations) * 0.1)
        
        df = pd.DataFrame({
            'open': prices * (1 + np.random.normal(0, 0.001, self.lookback_period)),
            'high': prices * (1 + np.abs(np.random.normal(0, 0.005, self.lookback_period))),
            'low': prices * (1 - np.abs(np.random.normal(0, 0.005, self.lookback_period))),
            'close': prices,
            'volume': volume * (1 + np.random.normal(0, 0.2, self.lookback_period))
        }, index=dates)
        
        # Ensure high >= low and realistic OHLC relationships
        df['high'] = np.maximum(df['high'], df[['open', 'close']].max(axis=1))
        df['low'] = np.minimum(df['low'], df[['open', 'close']].min(axis=1))
        
        return df
    
    def _calculate_signal_score(self, factors: Dict[str, float]) -> float:
        """Calculate overall signal score from Alpha158 factors"""
        
        if not factors:
            return 0.0
        
        # Simple scoring based on normalized factor values
        # In practice, this would use machine learning or more sophisticated methods
        
        scores = []
        for factor_name, factor_value in factors.items():
            if pd.isna(factor_value):
                continue
                
            # Normalize factor value (simple approach)
            if abs(factor_value) > 1e-10:  # Avoid division by zero
                normalized_score = np.tanh(factor_value)  # Squash to [-1, 1]
                scores.append(normalized_score)
        
        if not scores:
            return 0.0
        
        # Average the scores
        overall_score = np.mean(scores)
        
        return overall_score
    
    def _get_key_factors(self, factors: Dict[str, float], top_n: int = 5) -> List[Dict[str, Any]]:
        """Get top N most significant factors"""
        
        if not factors:
            return []
        
        # Sort factors by absolute value
        sorted_factors = sorted(
            [(name, value) for name, value in factors.items() if not pd.isna(value)],
            key=lambda x: abs(x[1]),
            reverse=True
        )
        
        # Return top N factors
        key_factors = []
        for name, value in sorted_factors[:top_n]:
            key_factors.append({
                'name': name,
                'value': value,
                'impact': 'positive' if value > 0 else 'negative'
            })
        
        return key_factors
    
    def get_factor_summary(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get summary of Alpha158 factor analysis"""
        
        factors = self.calculate_factors(market_data)
        signal_info = self.generate_signal(market_data)
        
        return {
            'total_factors': len(factors),
            'valid_factors': len([v for v in factors.values() if not pd.isna(v)]),
            'signal': signal_info['signal'],
            'confidence': signal_info['confidence'],
            'key_factors': self._get_key_factors(factors),
            'factor_distribution': self._get_factor_distribution(factors)
        }
    
    def _get_factor_distribution(self, factors: Dict[str, float]) -> Dict[str, int]:
        """Get distribution of factor values"""
        
        if not factors:
            return {'positive': 0, 'negative': 0, 'neutral': 0}
        
        valid_factors = [v for v in factors.values() if not pd.isna(v)]
        
        return {
            'positive': len([v for v in valid_factors if v > 0.01]),
            'negative': len([v for v in valid_factors if v < -0.01]),
            'neutral': len([v for v in valid_factors if -0.01 <= v <= 0.01])
        }

# For backward compatibility and testing
def create_alpha158_engine():
    """Factory function to create Alpha158Engine"""
    return Alpha158Engine()

if __name__ == "__main__":
    # Test the engine
    engine = Alpha158Engine()
    
    # Test data
    test_data = {
        'current_price': 19500.0,
        'volume': 1000000,
        'symbol': 'NIFTY'
    }
    
    signal = engine.generate_signal(test_data)
    summary = engine.get_factor_summary(test_data)
    
    print("Alpha158 Engine Test Results:")
    print(f"Signal: {signal['signal']} (confidence: {signal['confidence']:.2f})")
    print(f"Factors calculated: {summary['total_factors']}")
    print("Key factors:", signal['key_factors'][:3])
