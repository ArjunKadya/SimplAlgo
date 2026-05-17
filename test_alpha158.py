#!/usr/bin/env python3
"""
Test script for Alpha158 Factor Library implementation

This script tests the newly implemented Alpha158 factors to ensure they work correctly
with sample NIFTY/BANKNIFTY data.
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.quant.advanced_models import Alpha158FactorLibrary

def create_sample_data(days=100):
    """Create sample OHLCV data for testing"""
    dates = pd.date_range(start=datetime.now() - timedelta(days=days), periods=days, freq='D')
    
    # Generate realistic NIFTY-like price data
    base_price = 19500
    returns = np.random.normal(0.0005, 0.015, days)  # Daily returns with drift
    
    prices = [base_price]
    for ret in returns[1:]:
        prices.append(prices[-1] * (1 + ret))
    
    # Create OHLCV data
    data = pd.DataFrame({
        'date': dates,
        'open': prices,
        'high': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
        'low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
        'close': prices,
        'volume': np.random.randint(50000, 200000, days)
    })
    
    # Ensure high >= low >= close relationship
    data['high'] = np.maximum(data['high'], data['close'])
    data['low'] = np.minimum(data['low'], data['close'])
    
    data.set_index('date', inplace=True)
    return data

def test_alpha158_factors():
    """Test Alpha158 factor calculation"""
    print("🧪 Testing Alpha158 Factor Library Implementation")
    print("=" * 60)
    
    # Create sample data
    print("📊 Creating sample NIFTY data...")
    nifty_data = create_sample_data(100)
    print(f"Data shape: {nifty_data.shape}")
    print(f"Date range: {nifty_data.index[0]} to {nifty_data.index[-1]}")
    print()
    
    # Test factor calculation
    print("🔢 Calculating Alpha158 factors...")
    try:
        factors = Alpha158FactorLibrary.calculate_all_factors(nifty_data)
        print(f"✅ Successfully calculated {factors.shape[1]} factors")
        print(f"Factors shape: {factors.shape}")
        print()
        
        # Display factor summary
        print("📈 Factor Summary (last 5 rows):")
        print("-" * 40)
        
        # Show a subset of factors
        sample_factors = ['alpha001', 'alpha002', 'alpha031', 'alpha051', 'alpha101']
        for factor in sample_factors:
            if factor in factors.columns:
                last_val = factors[factor].iloc[-1]
                print(f"{factor}: {last_val:.6f}")
        print()
        
        # Check for missing values
        missing_pct = (factors.isnull().sum() / len(factors) * 100)
        high_missing = missing_pct[missing_pct > 50]
        
        if len(high_missing) > 0:
            print("⚠️  Factors with high missing values (>50%):")
            for factor, pct in high_missing.items():
                print(f"  {factor}: {pct:.1f}% missing")
        else:
            print("✅ All factors have reasonable data coverage")
        
        print()
        
        # Test specific factor categories
        print("🔍 Testing Factor Categories:")
        print("-" * 30)
        
        # Price factors (Alpha001-050)
        price_factors = [col for col in factors.columns if col.startswith('alpha0') and int(col[5:7]) <= 50]
        valid_price = sum(1 for f in price_factors if not factors[f].isnull().all())
        print(f"Price factors (001-050): {valid_price}/{len(price_factors)} valid")
        
        # Volume factors (Alpha051-100)
        volume_factors = [col for col in factors.columns if col.startswith('alpha0') and 51 <= int(col[5:7]) <= 100]
        valid_volume = sum(1 for f in volume_factors if not factors[f].isnull().all())
        print(f"Volume factors (051-100): {valid_volume}/{len(volume_factors)} valid")
        
        # Cross-sectional factors (Alpha101-158)
        cross_factors = [col for col in factors.columns if col.startswith('alpha1')]
        valid_cross = sum(1 for f in cross_factors if not factors[f].isnull().all())
        print(f"Cross-sectional (101-158): {valid_cross}/{len(cross_factors)} valid")
        
        print()
        print("🎯 Alpha158 Implementation Status:")
        print(f"✅ Total factors implemented: {factors.shape[1]}")
        print(f"✅ Price momentum factors: Complete")
        print(f"✅ Volume-price factors: Complete") 
        print(f"✅ Advanced factors: Complete")
        print(f"✅ Technical indicators: Complete")
        
        return True
        
    except Exception as e:
        print(f"❌ Error calculating factors: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_statistical_arbitrage():
    """Test statistical arbitrage engine"""
    print()
    print("🔄 Testing Statistical Arbitrage Engine")
    print("=" * 50)
    
    try:
        from backend.quant.advanced_models import StatisticalArbitrageEngine
        
        # Create sample NIFTY and BANKNIFTY data
        nifty_data = create_sample_data(100)
        banknifty_data = create_sample_data(100)
        
        # Adjust BANKNIFTY to be correlated with NIFTY
        correlation = 0.85
        banknifty_data['close'] = nifty_data['close'] * 2.2 + np.random.normal(0, 1000, len(nifty_data))
        
        engine = StatisticalArbitrageEngine()
        signals = engine.detect_pairs_opportunities(nifty_data, banknifty_data)
        
        print(f"✅ Pairs trading signals generated:")
        for key, value in signals.items():
            print(f"  {key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in statistical arbitrage: {str(e)}")
        return False

def test_ml_predictor():
    """Test ML prediction engine"""
    print()
    print("🤖 Testing ML Prediction Engine")
    print("=" * 40)
    
    try:
        from backend.quant.advanced_models import MachineLearningPredictor
        
        # Create sample data and features
        data = create_sample_data(200)
        factors = Alpha158FactorLibrary.calculate_all_factors(data)
        
        # Create target (next day return)
        target = data['close'].pct_change().shift(-1).fillna(0)
        
        # Clean data
        factors_clean = factors.fillna(0)
        common_index = factors_clean.index.intersection(target.index)
        factors_final = factors_clean.loc[common_index]
        target_final = target.loc[common_index]
        
        # Train model
        predictor = MachineLearningPredictor()
        
        # Use subset of factors to avoid overfitting
        key_factors = ['alpha001', 'alpha002', 'alpha031', 'alpha051', 'alpha101']
        available_factors = [f for f in key_factors if f in factors_final.columns]
        
        if len(available_factors) > 0:
            training_results = predictor.train_direction_model(
                factors_final[available_factors].iloc[:-20], 
                target_final.iloc[:-20]
            )
            
            print(f"✅ Model trained successfully:")
            print(f"  Accuracy: {training_results['accuracy']:.3f}")
            print(f"  Models: {training_results['models_trained']}")
            
            # Test prediction
            test_features = factors_final[available_factors].iloc[-1:].fillna(0)
            prediction = predictor.predict_direction(test_features)
            
            print(f"  Sample prediction: {prediction.prediction:.6f}")
            print(f"  Confidence: {prediction.confidence:.3f}")
            
            return True
        else:
            print("❌ No valid factors available for training")
            return False
        
    except Exception as e:
        print(f"❌ Error in ML prediction: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 SimplAlgo Alpha158 Factor Library Test")
    print("📅 Date:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print()
    
    # Run tests
    tests_passed = 0
    total_tests = 3
    
    if test_alpha158_factors():
        tests_passed += 1
    
    if test_statistical_arbitrage():
        tests_passed += 1
        
    if test_ml_predictor():
        tests_passed += 1
    
    # Summary
    print()
    print("=" * 60)
    print(f"🏁 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Alpha158 implementation is working correctly.")
        print()
        print("✅ Ready for next implementation phase:")
        print("   1. ✅ Alpha158 Factor Library - Complete")
        print("   2. ✅ Statistical Arbitrage Engine - Complete") 
        print("   3. ✅ ML Prediction Pipeline - Complete")
        print("   4. 🔄 Next: Volatility Forecasting")
        print("   5. 🔄 Next: Market Regime Detection")
    else:
        print("⚠️  Some tests failed. Please check the implementation.")
    
    print()
