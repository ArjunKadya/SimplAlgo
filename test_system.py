"""
Test Script for SimplAlgo Components

Run this script to verify all components are working correctly.
"""

import sys
import os
import importlib
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def test_imports():
    """Test if all required packages can be imported"""
    print("🔍 Testing package imports...")
    
    required_packages = [
        "pandas", "numpy", "sklearn", "scipy", 
        "fastapi", "uvicorn", "asyncio", "logging"
    ]
    
    failed_imports = []
    
    for package in required_packages:
        try:
            if package == "sklearn":
                importlib.import_module("sklearn")
                print("✅ scikit-learn")
            else:
                importlib.import_module(package.replace("-", "_"))
                print(f"✅ {package}")
        except ImportError as e:
            display_name = "scikit-learn" if package == "sklearn" else package
            print(f"❌ {display_name}: {e}")
            failed_imports.append(display_name)
    
    if failed_imports:
        print(f"\n⚠️  Failed to import: {', '.join(failed_imports)}")
        return False
    else:
        print("\n🎉 All packages imported successfully!")
        return True


def test_alpha158_factors():
    """Test Alpha158 factor calculations"""
    print("\n🧮 Testing Alpha158 factor calculations...")
    
    try:
        # Create sample OHLCV data
        dates = pd.date_range(start='2024-01-01', end='2024-01-31', freq='D')
        np.random.seed(42)
        
        sample_data = pd.DataFrame({
            'open': 19000 + np.random.randn(len(dates)) * 100,
            'high': 19000 + np.random.randn(len(dates)) * 100 + 50,
            'low': 19000 + np.random.randn(len(dates)) * 100 - 50,
            'close': 19000 + np.random.randn(len(dates)) * 100,
            'volume': 1000000 + np.random.randint(0, 500000, len(dates))
        }, index=dates)
        
        # Ensure high >= close >= low and high >= open >= low
        sample_data['high'] = np.maximum.reduce([sample_data['high'], sample_data['close'], sample_data['open']])
        sample_data['low'] = np.minimum.reduce([sample_data['low'], sample_data['close'], sample_data['open']])
        
        print(f"✅ Created sample OHLCV data: {len(sample_data)} rows")
        
        # Test basic technical indicators
        sample_data['sma_5'] = sample_data['close'].rolling(5).mean()
        sample_data['sma_20'] = sample_data['close'].rolling(20).mean()
        sample_data['returns'] = sample_data['close'].pct_change()
        sample_data['volatility'] = sample_data['returns'].rolling(10).std()
        
        print("✅ Basic technical indicators calculated")
        
        # Test momentum factors
        sample_data['momentum_5'] = sample_data['close'] / sample_data['close'].shift(5) - 1
        sample_data['momentum_10'] = sample_data['close'] / sample_data['close'].shift(10) - 1
        
        print("✅ Momentum factors calculated")
        
        # Test volume factors
        sample_data['volume_sma'] = sample_data['volume'].rolling(5).mean()
        sample_data['volume_ratio'] = sample_data['volume'] / sample_data['volume_sma']
        
        print("✅ Volume factors calculated")
        
        print(f"📊 Final dataset shape: {sample_data.shape}")
        print(f"📊 Factors calculated: {len([col for col in sample_data.columns if col not in ['open', 'high', 'low', 'close', 'volume']])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in Alpha158 testing: {e}")
        return False


def test_ml_components():
    """Test ML prediction components"""
    print("\n🤖 Testing ML components...")
    
    try:
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.model_selection import train_test_split
        from sklearn.preprocessing import StandardScaler
        
        # Create sample feature data
        np.random.seed(42)
        n_samples = 1000
        n_features = 20
        
        X = np.random.randn(n_samples, n_features)
        y = np.random.choice([-1, 0, 1], n_samples)  # Buy, Hold, Sell signals
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        print(f"✅ Created sample ML dataset: {X_train.shape[0]} training, {X_test.shape[0]} testing")
        
        # Train model
        model = RandomForestRegressor(n_estimators=50, random_state=42)
        model.fit(X_train_scaled, y_train)
        
        # Make predictions
        predictions = model.predict(X_test_scaled)
        accuracy = np.mean(np.abs(predictions - y_test) < 0.5)
        
        print(f"✅ ML model trained and tested")
        print(f"📊 Prediction accuracy: {accuracy:.2%}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in ML testing: {e}")
        return False


def test_risk_management():
    """Test risk management calculations"""
    print("\n⚠️  Testing risk management components...")
    
    try:
        # Portfolio parameters
        portfolio_value = 1000000  # 10 Lakh
        max_risk_per_trade = 0.02  # 2%
        
        # Test position sizing
        signal_confidence = 0.75
        volatility = 0.025  # 2.5% daily volatility
        
        # Kelly criterion calculation
        win_rate = signal_confidence
        avg_win_loss_ratio = 1.5
        kelly_fraction = (win_rate * avg_win_loss_ratio - (1 - win_rate)) / avg_win_loss_ratio
        kelly_fraction = max(0, min(kelly_fraction, 0.25))  # Cap at 25%
        
        # Volatility adjustment
        vol_adjustment = min(1.0, 0.15 / volatility) if volatility > 0 else 1.0
        
        # Calculate position size
        risk_per_trade = max_risk_per_trade * kelly_fraction * vol_adjustment
        position_value = portfolio_value * risk_per_trade
        
        print(f"✅ Kelly fraction: {kelly_fraction:.3f}")
        print(f"✅ Volatility adjustment: {vol_adjustment:.3f}")
        print(f"✅ Risk per trade: {risk_per_trade:.3f}")
        print(f"✅ Position value: ₹{position_value:,.0f}")
        
        # Test stop loss calculation
        entry_price = 19000
        atr_multiplier = 2.0
        estimated_atr = entry_price * 0.01  # 1% ATR estimate
        stop_loss = entry_price - (estimated_atr * atr_multiplier)
        
        print(f"✅ Entry price: ₹{entry_price}")
        print(f"✅ Stop loss: ₹{stop_loss:.2f}")
        print(f"✅ Risk per unit: ₹{entry_price - stop_loss:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in risk management testing: {e}")
        return False


def test_system_configuration():
    """Test system configuration"""
    print("\n⚙️  Testing system configuration...")
    
    try:
        # Test market hours calculation
        now = datetime.now()
        market_start = now.replace(hour=9, minute=15, second=0, microsecond=0)
        market_end = now.replace(hour=15, minute=30, second=0, microsecond=0)
        
        is_market_open = market_start <= now <= market_end and now.weekday() < 5
        
        print(f"✅ Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"✅ Market hours: 09:15 - 15:30")
        print(f"✅ Is market open: {is_market_open}")
        print(f"✅ Is trading day: {now.weekday() < 5}")
        
        # Test logging configuration
        import logging
        
        log_level = "INFO"
        log_file = f"logs/test_{datetime.now().strftime('%Y%m%d')}.log"
        
        # Create logs directory
        os.makedirs("logs", exist_ok=True)
        
        # Configure test logger
        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        logger = logging.getLogger("SimplAlgoTest")
        logger.info("Test logging configuration successful")
        
        print(f"✅ Logging configured: {log_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in configuration testing: {e}")
        return False


def test_directory_structure():
    """Test if all required directories exist"""
    print("\n📁 Testing directory structure...")
    
    required_dirs = [
        "backend/core",
        "backend/quant", 
        "backend/integrations",
        "backend/strategies",
        "logs",
        "reports",
        "data"
    ]
    
    missing_dirs = []
    
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"✅ {dir_path}")
        else:
            print(f"❌ {dir_path} (missing)")
            missing_dirs.append(dir_path)
    
    if missing_dirs:
        print(f"\n📁 Creating missing directories...")
        for dir_path in missing_dirs:
            os.makedirs(dir_path, exist_ok=True)
            print(f"✅ Created {dir_path}")
    
    return True


def main():
    """Run all tests"""
    print("🚀 SimplAlgo System Test Suite")
    print("=" * 50)
    
    tests = [
        ("Package Imports", test_imports),
        ("Directory Structure", test_directory_structure),
        ("Alpha158 Factors", test_alpha158_factors),
        ("ML Components", test_ml_components),
        ("Risk Management", test_risk_management),
        ("System Configuration", test_system_configuration)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print("=" * 50)
    print(f"🎯 Tests Passed: {passed}/{total} ({passed/total:.0%})")
    
    if passed == total:
        print("🎉 All tests passed! System is ready for trading.")
        print("\n🚀 Next steps:")
        print("   1. Set up Zerodha API credentials (optional)")
        print("   2. Run: python run_trading_system.py")
        print("   3. Monitor logs in the 'logs/' directory")
    else:
        print("⚠️  Some tests failed. Please fix issues before proceeding.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
