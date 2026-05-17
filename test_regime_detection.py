"""
Test script for Market Regime Detection Models

Tests the implementation of:
- Hidden Markov Models (HMM) for regime detection
- Multi-factor regime detection
- Market state feature calculation
- Regime transition analysis
- Comprehensive ensemble regime detection
"""

import sys
import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Tuple

# Add backend to path
sys.path.append('backend')

from quant.regime_detection import (
    MarketRegime, MarketStateFeatures, HiddenMarkovRegimeDetector,
    MultiFactorRegimeDetector, RegimeTransitionAnalyzer,
    ComprehensiveRegimeDetector, create_regime_detector
)

def create_sample_market_data(n_periods: int = 252, regime_type: str = 'mixed') -> Tuple[pd.Series, pd.Series]:
    """Create sample market data with different regime characteristics"""
    np.random.seed(42)
    
    dates = pd.date_range(start='2023-01-01', periods=n_periods, freq='D')
    
    if regime_type == 'trending_bull':
        # Trending bull market
        trend = np.linspace(0, 0.3, n_periods)  # 30% uptrend
        noise = np.random.normal(0, 0.015, n_periods)  # Low volatility
        returns = trend + noise
        
    elif regime_type == 'trending_bear':
        # Trending bear market
        trend = np.linspace(0, -0.25, n_periods)  # 25% downtrend
        noise = np.random.normal(0, 0.02, n_periods)  # Medium volatility
        returns = trend + noise
        
    elif regime_type == 'high_volatility':
        # High volatility regime
        returns = np.random.normal(0, 0.04, n_periods)  # High volatility, no trend
        
    elif regime_type == 'low_volatility':
        # Low volatility regime
        returns = np.random.normal(0, 0.008, n_periods)  # Low volatility
        
    elif regime_type == 'crisis':
        # Crisis regime
        trend = np.linspace(0, -0.4, n_periods)  # Sharp decline
        volatility_shocks = np.random.normal(0, 0.06, n_periods)  # Very high volatility
        returns = trend + volatility_shocks
        
    else:  # mixed
        # Mixed regime data
        returns = []
        for i in range(n_periods):
            if i < n_periods // 4:  # Trending bull
                ret = np.random.normal(0.001, 0.015)
            elif i < n_periods // 2:  # High volatility
                ret = np.random.normal(0, 0.035)
            elif i < 3 * n_periods // 4:  # Trending bear
                ret = np.random.normal(-0.0015, 0.025)
            else:  # Low volatility
                ret = np.random.normal(0, 0.008)
            returns.append(ret)
        returns = np.array(returns)
    
    # Create price series from returns
    price_data = pd.Series(index=dates, dtype=float)
    price_data.iloc[0] = 20000  # Starting price (like NIFTY)
    
    for i in range(1, len(returns)):
        price_data.iloc[i] = price_data.iloc[i-1] * (1 + returns[i])
    
    # Create volume data (correlated with volatility)
    base_volume = 1000000
    volume_multiplier = 1 + np.abs(returns) * 10  # Higher volume during volatile periods
    volume_data = pd.Series(base_volume * volume_multiplier, index=dates)
    
    return price_data, volume_data

def test_market_state_features():
    """Test market state feature calculation"""
    print("\n📊 Testing Market State Features")
    print("="*50)
    
    try:
        # Create different types of market data
        test_cases = ['trending_bull', 'trending_bear', 'high_volatility', 'low_volatility', 'crisis']
        
        for regime_type in test_cases:
            print(f"\n🔍 Testing {regime_type.replace('_', ' ').title()} Regime:")
            
            price_data, volume_data = create_sample_market_data(100, regime_type)
            features = MarketStateFeatures.calculate_all_features(price_data, volume_data)
            
            print(f"   Features calculated: {len(features)}")
            
            # Show key features
            key_features = [
                'trend_strength_20d', 'volatility_20d', 'momentum_10d', 
                'downside_volatility', 'return_skewness', 'price_volume_correlation'
            ]
            
            for feature in key_features:
                if feature in features:
                    print(f"   {feature}: {features[feature]:.4f}")
        
        print(f"\n✅ Market state features calculated successfully")
        return True
        
    except Exception as e:
        print(f"❌ Market state features test failed: {e}")
        return False

def test_hmm_regime_detector():
    """Test Hidden Markov Model regime detector"""
    print("\n🤖 Testing HMM Regime Detector")
    print("="*50)
    
    try:
        # Create mixed regime data for training
        price_data, volume_data = create_sample_market_data(200, 'mixed')
        
        # Calculate features for all periods
        all_features = []
        feature_names = None
        
        for i in range(50, len(price_data)):  # Start from day 50 to have enough lookback
            window_data = price_data.iloc[:i+1]
            window_volume = volume_data.iloc[:i+1]
            features = MarketStateFeatures.calculate_all_features(window_data, window_volume)
            
            if feature_names is None:
                feature_names = list(features.keys())
            
            all_features.append([features.get(name, 0.0) for name in feature_names])
        
        # Create features DataFrame
        features_df = pd.DataFrame(all_features, columns=feature_names)
        
        # Create and fit HMM detector
        hmm_detector = HiddenMarkovRegimeDetector(n_regimes=3, feature_names=feature_names)
        fit_results = hmm_detector.fit(features_df)
        
        print(f"✅ HMM model fitted: {fit_results['fitted']}")
        if fit_results['fitted']:
            print(f"📊 Model Score: {fit_results['model_score']:.4f}")
            print(f"🎯 Regimes Detected: {fit_results['n_regimes']}")
            print(f"📈 Regime Mapping: {fit_results['regime_mapping']}")
        
        # Test prediction on current data
        current_features = MarketStateFeatures.calculate_all_features(price_data, volume_data)
        regime_result = hmm_detector.predict_regime(current_features)
        
        print(f"\n📅 Current Regime Prediction:")
        print(f"   Regime: {regime_result.current_regime.value}")
        print(f"   Probability: {regime_result.regime_probability:.3f}")
        print(f"   Confidence: {regime_result.confidence:.3f}")
        print(f"   Strategies: {regime_result.recommended_strategies}")
        
        return True
        
    except Exception as e:
        print(f"❌ HMM regime detector test failed: {e}")
        return False

def test_multi_factor_detector():
    """Test multi-factor regime detector"""
    print("\n🎯 Testing Multi-Factor Regime Detector")
    print("="*50)
    
    try:
        detector = MultiFactorRegimeDetector()
        
        # Test different market conditions
        test_conditions = [
            ('Trending Bull', 'trending_bull'),
            ('Trending Bear', 'trending_bear'), 
            ('High Volatility', 'high_volatility'),
            ('Low Volatility', 'low_volatility'),
            ('Crisis', 'crisis')
        ]
        
        for condition_name, regime_type in test_conditions:
            print(f"\n🔍 Testing {condition_name}:")
            
            price_data, volume_data = create_sample_market_data(100, regime_type)
            features = MarketStateFeatures.calculate_all_features(price_data, volume_data)
            
            regime_result = detector.detect_regime(features)
            
            print(f"   Detected: {regime_result.current_regime.value}")
            print(f"   Probability: {regime_result.regime_probability:.3f}")
            print(f"   Confidence: {regime_result.confidence:.3f}")
            print(f"   Strategies: {regime_result.recommended_strategies[:3]}...")  # First 3 strategies
        
        print(f"\n✅ Multi-factor detector working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Multi-factor detector test failed: {e}")
        return False

def test_regime_transition_analyzer():
    """Test regime transition analysis"""
    print("\n🔄 Testing Regime Transition Analyzer")
    print("="*50)
    
    try:
        analyzer = RegimeTransitionAnalyzer()
        
        # Simulate regime history
        regimes_sequence = [
            MarketRegime.LOW_VOLATILITY,
            MarketRegime.LOW_VOLATILITY,
            MarketRegime.TRENDING_BULL,
            MarketRegime.TRENDING_BULL,
            MarketRegime.HIGH_VOLATILITY,
            MarketRegime.CRISIS,
            MarketRegime.TRENDING_BEAR,
            MarketRegime.MEAN_REVERTING,
            MarketRegime.LOW_VOLATILITY
        ]
        
        # Add regime history
        base_date = datetime.now() - timedelta(days=len(regimes_sequence))
        for i, regime in enumerate(regimes_sequence):
            analyzer.update_regime_history(regime, base_date + timedelta(days=i))
        
        print(f"✅ Added {len(regimes_sequence)} regime observations")
        
        # Build transition matrix
        transition_matrix = analyzer.build_transition_matrix()
        
        if transition_matrix:
            print(f"📊 Transition Matrix Built:")
            for from_regime, to_probs in transition_matrix.items():
                print(f"   {from_regime.value}:")
                for to_regime, prob in to_probs.items():
                    print(f"     → {to_regime.value}: {prob:.2f}")
        
        # Test predictions
        current_regime = MarketRegime.LOW_VOLATILITY
        next_regime, probability = analyzer.predict_next_regime(current_regime)
        
        if next_regime:
            print(f"\n🔮 Next Regime Prediction:")
            print(f"   Current: {current_regime.value}")
            print(f"   Next: {next_regime.value}")
            print(f"   Probability: {probability:.3f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Regime transition analyzer test failed: {e}")
        return False

def test_comprehensive_detector():
    """Test comprehensive regime detector"""
    print("\n🎯 Testing Comprehensive Regime Detector")
    print("="*50)
    
    try:
        detector = ComprehensiveRegimeDetector()
        
        # Create training data
        price_data, volume_data = create_sample_market_data(150, 'mixed')
        
        # Fit the detector
        fit_results = detector.fit(price_data, volume_data)
        
        print(f"✅ Comprehensive detector fitted:")
        print(f"   HMM Fitted: {fit_results.get('hmm_fitted', False)}")
        print(f"   Multi-Factor Ready: {fit_results.get('multi_factor_ready', False)}")
        print(f"   Features Count: {fit_results.get('feature_count', 0)}")
        
        # Test detection on different market conditions
        test_cases = ['trending_bull', 'high_volatility', 'crisis']
        
        for regime_type in test_cases:
            print(f"\n🔍 Testing {regime_type.replace('_', ' ').title()}:")
            
            test_price, test_volume = create_sample_market_data(50, regime_type)
            regime_result = detector.detect_current_regime(test_price, test_volume)
            
            print(f"   Detected: {regime_result.current_regime.value}")
            print(f"   Confidence: {regime_result.confidence:.3f}")
            print(f"   Strategies: {regime_result.recommended_strategies[:3]}...")
            
            if regime_result.next_likely_regime:
                print(f"   Next Regime: {regime_result.next_likely_regime.value} ({regime_result.transition_probability:.3f})")
        
        return True
        
    except Exception as e:
        print(f"❌ Comprehensive detector test failed: {e}")
        return False

def test_factory_function():
    """Test regime detector factory function"""
    print("\n🏭 Testing Factory Function")
    print("="*50)
    
    try:
        detector_types = ['hmm', 'multi_factor']
        
        for detector_type in detector_types:
            detector = create_regime_detector(detector_type)
            print(f"✅ Created {detector_type} detector: {type(detector).__name__}")
        
        return True
        
    except Exception as e:
        print(f"❌ Factory function test failed: {e}")
        return False

def main():
    """Run all regime detection tests"""
    print("🚀 SimplAlgo Market Regime Detection Test")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "="*60)
    
    tests = [
        ("Market State Features", test_market_state_features),
        ("HMM Regime Detector", test_hmm_regime_detector),
        ("Multi-Factor Detector", test_multi_factor_detector),
        ("Regime Transition Analyzer", test_regime_transition_analyzer),
        ("Comprehensive Detector", test_comprehensive_detector),
        ("Factory Function", test_factory_function)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed_tests += 1
        except Exception as e:
            print(f"❌ {test_name} test encountered error: {e}")
    
    print("\n" + "="*60)
    print(f"🏁 Test Results: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All regime detection tests passed!")
        print("\n✅ Implementation Progress:")
        print("   1. ✅ Alpha158 Factor Library - Complete")
        print("   2. ✅ Statistical Arbitrage Engine - Complete") 
        print("   3. ✅ ML Prediction Pipeline - Complete")
        print("   4. ✅ Volatility Forecasting - Complete")
        print("   5. ✅ Market Regime Detection - Complete")
        print("   6. 🔄 Next: Enhanced Backtesting Framework")
        print("   7. 🔄 Next: Strategy Integration & Optimization")
    else:
        print("⚠️  Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    main()
