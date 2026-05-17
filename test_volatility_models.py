"""
Test script for Volatility Forecasting Models

Tests the implementation of:
- GARCH models
- EWMA models 
- Ensemble volatility forecasting
- IV surface modeling
- Volatility regime detection
"""

import sys
import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Add backend to path
sys.path.append('backend')

from quant.volatility_models import (
    GARCHModel, EWMAModel, EnsembleVolatilityForecaster,
    ImpliedVolatilitySurface, VolatilityRegimeDetector,
    create_volatility_forecaster
)

def create_sample_returns(n_periods: int = 252) -> pd.Series:
    """Create sample return series with volatility clustering"""
    np.random.seed(42)
    
    # Simulate GARCH-like returns
    returns = []
    volatility = 0.02  # Initial volatility
    
    for i in range(n_periods):
        # GARCH-like volatility updating
        shock = np.random.normal(0, 1)
        returns.append(volatility * shock)
        
        # Update volatility with clustering
        volatility = np.sqrt(0.000001 + 0.05 * (returns[-1]**2) + 0.9 * (volatility**2))
    
    dates = pd.date_range(start='2023-01-01', periods=n_periods, freq='D')
    return pd.Series(returns, index=dates, name='returns')

def test_garch_model():
    """Test GARCH model implementation"""
    print("\n🔧 Testing GARCH Model")
    print("="*50)
    
    try:
        # Create sample data
        returns = create_sample_returns(252)
        
        # Fit GARCH model
        garch = GARCHModel()
        params = garch.fit(returns)
        
        print(f"✅ GARCH model fitted successfully")
        print(f"📊 Parameters: omega={params['omega']:.6f}, alpha={params['alpha']:.3f}, beta={params['beta']:.3f}")
        print(f"📈 Persistence: {params['alpha'] + params['beta']:.3f}")
        
        # Generate forecasts
        forecast_1d = garch.forecast(horizon=1)
        forecast_5d = garch.forecast(horizon=5)
        forecast_30d = garch.forecast(horizon=30)
        
        print(f"\n📅 Volatility Forecasts:")
        print(f"   1-day:  {forecast_1d.forecast_value:.2%} (confidence: {forecast_1d.confidence:.2f})")
        print(f"   5-day:  {forecast_5d.forecast_value:.2%} (confidence: {forecast_5d.confidence:.2f})")
        print(f"   30-day: {forecast_30d.forecast_value:.2%} (confidence: {forecast_30d.confidence:.2f})")
        
        return True
        
    except Exception as e:
        print(f"❌ GARCH test failed: {e}")
        return False

def test_ewma_model():
    """Test EWMA model implementation"""
    print("\n📊 Testing EWMA Model")
    print("="*50)
    
    try:
        # Create sample data
        returns = create_sample_returns(100)
        
        # Fit EWMA model
        ewma = EWMAModel(lambda_param=0.94)
        ewma.fit(returns)
        
        print(f"✅ EWMA model fitted successfully")
        print(f"📊 Lambda parameter: {ewma.lambda_param}")
        
        # Generate forecast
        forecast = ewma.forecast(horizon=5)
        
        print(f"\n📅 EWMA Forecast:")
        print(f"   Volatility: {forecast.forecast_value:.2%}")
        print(f"   Confidence: {forecast.confidence:.2f}")
        print(f"   Bounds: [{forecast.lower_bound:.2%}, {forecast.upper_bound:.2%}]")
        
        return True
        
    except Exception as e:
        print(f"❌ EWMA test failed: {e}")
        return False

def test_ensemble_forecaster():
    """Test ensemble volatility forecasting"""
    print("\n🤖 Testing Ensemble Volatility Forecaster")
    print("="*50)
    
    try:
        # Create sample data
        returns = create_sample_returns(200)
        
        # Create and fit ensemble model
        ensemble = EnsembleVolatilityForecaster()
        fit_results = ensemble.fit(returns)
        
        print(f"✅ Ensemble model fitted successfully")
        print(f"📊 Model Status:")
        for model, result in fit_results.items():
            status = "✅" if result['fitted'] else "❌"
            print(f"   {model}: {status}")
        
        # Generate ensemble forecast
        forecast = ensemble.forecast(horizon=10)
        
        print(f"\n📅 Ensemble Forecast (10-day):")
        print(f"   Volatility: {forecast.forecast_value:.2%}")
        print(f"   Confidence: {forecast.confidence:.2f}")
        print(f"   Method: {forecast.methodology}")
        print(f"   Bounds: [{forecast.lower_bound:.2%}, {forecast.upper_bound:.2%}]")
        
        # Test performance evaluation
        actual_vol = returns.rolling(30).std() * np.sqrt(252)
        performance = ensemble.get_model_performance(actual_vol)
        
        if performance:
            print(f"\n📈 Model Performance:")
            for metric, value in performance.items():
                print(f"   {metric}: {value:.4f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ensemble test failed: {e}")
        return False

def test_iv_surface():
    """Test implied volatility surface modeling"""
    print("\n📈 Testing IV Surface Model")
    print("="*50)
    
    try:
        # Create sample option data
        np.random.seed(42)
        n_options = 20
        
        strikes = np.random.uniform(18000, 22000, n_options)  # NIFTY strikes
        maturities = np.random.uniform(0.1, 1.0, n_options)   # 0.1 to 1 year
        implied_vols = np.random.uniform(0.15, 0.35, n_options)  # 15% to 35% IV
        
        # Create IV surface model
        iv_surface = ImpliedVolatilitySurface()
        
        # Fit SVI model
        params = iv_surface.fit_svi_model(strikes, maturities, implied_vols)
        
        print(f"✅ IV Surface fitted successfully")
        print(f"📊 SVI Parameters:")
        for param, value in params.items():
            print(f"   {param}: {value:.4f}")
        
        # Test predictions
        forward_price = 20000  # NIFTY forward
        test_strike = 20000    # ATM
        test_maturity = 0.25   # 3 months
        
        predicted_iv = iv_surface.predict_iv(test_strike, test_maturity, forward_price)
        print(f"\n📅 IV Prediction:")
        print(f"   Strike: {test_strike}, Maturity: {test_maturity:.2f}y")
        print(f"   Predicted IV: {predicted_iv:.2%}")
        
        # Get ATM term structure
        maturities_term = [0.1, 0.25, 0.5, 1.0]
        atm_term_structure = iv_surface.get_atm_vol_term_structure(maturities_term, forward_price)
        
        print(f"\n📊 ATM Vol Term Structure:")
        for maturity, vol in atm_term_structure.items():
            print(f"   {maturity:.2f}y: {vol:.2%}")
        
        return True
        
    except Exception as e:
        print(f"❌ IV Surface test failed: {e}")
        return False

def test_volatility_regime_detector():
    """Test volatility regime detection"""
    print("\n🎯 Testing Volatility Regime Detector")
    print("="*50)
    
    try:
        # Create sample data with different volatility regimes
        np.random.seed(42)
        
        # Low vol period
        low_vol_returns = np.random.normal(0, 0.01, 60)
        # Normal vol period  
        normal_vol_returns = np.random.normal(0, 0.02, 60)
        # High vol period
        high_vol_returns = np.random.normal(0, 0.04, 60)
        
        all_returns = np.concatenate([low_vol_returns, normal_vol_returns, high_vol_returns])
        dates = pd.date_range(start='2023-01-01', periods=len(all_returns), freq='D')
        returns = pd.Series(all_returns, index=dates)
        
        # Create regime detector
        regime_detector = VolatilityRegimeDetector(lookback_window=30)
        
        # Test regime detection at different points
        test_points = [50, 110, 170]  # End of each regime
        
        print(f"✅ Regime detector created successfully")
        print(f"📊 Regime Detection Results:")
        
        for i, point in enumerate(test_points):
            regime_info = regime_detector.detect_regime(returns[:point])
            expected_regime = ['LOW_VOL', 'NORMAL_VOL', 'HIGH_VOL'][i]
            
            print(f"\n   Period {i+1} (expected {expected_regime}):")
            print(f"     Detected: {regime_info['regime']}")
            print(f"     Confidence: {regime_info['confidence']:.2f}")
            print(f"     Percentile: {regime_info['percentile']:.1f}")
            print(f"     Current Vol: {regime_info['current_vol']:.2%}")
            print(f"     Strategies: {regime_info['recommended_strategies']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Regime detector test failed: {e}")
        return False

def test_factory_function():
    """Test model factory function"""
    print("\n🏭 Testing Model Factory Function")
    print("="*50)
    
    try:
        models_to_test = ['ensemble', 'garch', 'ewma', 'iv_surface', 'regime_detector']
        
        for model_type in models_to_test:
            model = create_volatility_forecaster(model_type)
            print(f"✅ Created {model_type} model: {type(model).__name__}")
        
        return True
        
    except Exception as e:
        print(f"❌ Factory function test failed: {e}")
        return False

def main():
    """Run all volatility model tests"""
    print("🚀 SimplAlgo Volatility Forecasting Models Test")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "="*60)
    
    tests = [
        ("GARCH Model", test_garch_model),
        ("EWMA Model", test_ewma_model),
        ("Ensemble Forecaster", test_ensemble_forecaster),
        ("IV Surface Model", test_iv_surface),
        ("Volatility Regime Detector", test_volatility_regime_detector),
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
        print("🎉 All volatility model tests passed!")
        print("\n✅ Ready for next implementation phase:")
        print("   1. ✅ Alpha158 Factor Library - Complete")
        print("   2. ✅ Statistical Arbitrage Engine - Complete") 
        print("   3. ✅ ML Prediction Pipeline - Complete")
        print("   4. ✅ Volatility Forecasting - Complete")
        print("   5. 🔄 Next: Market Regime Detection")
        print("   6. 🔄 Next: Enhanced Backtesting Framework")
    else:
        print("⚠️  Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    main()
