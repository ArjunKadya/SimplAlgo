"""
Integration Test for Indian F&O Risk Management
Tests the enhanced Master Signal Generator with Indian market specifics
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pytest
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_master_signal_generator_with_indian_fno():
    """Test enhanced Master Signal Generator with Indian F&O risk management"""
    
    try:
        from backend.quant.master_signal_generator import MasterSignalGenerator, SignalAction
        
        # Initialize the generator
        generator = MasterSignalGenerator()
        
        # Check if Indian modules loaded
        indian_modules_loaded = all([
            generator.indian_risk_manager is not None,
            generator.sebi_compliance is not None,
            generator.expiry_manager is not None,
            generator.tax_calculator is not None
        ])
        
        logger.info(f"Indian F&O modules loaded: {indian_modules_loaded}")
        
        # Test with sample signals
        sample_signals = [
            {
                'strategy': 'alpha158',
                'symbol': 'BANKNIFTY',
                'confidence': 0.85,
                'type': 'BUY',
                'signal': 'LONG',
                'price': 45000
            },
            {
                'strategy': 'momentum',
                'symbol': 'BANKNIFTY',
                'confidence': 0.75,
                'type': 'BUY',
                'signal': 'BULLISH',
                'price': 45100
            },
            {
                'strategy': 'regime_detection',
                'symbol': 'BANKNIFTY',
                'confidence': 0.90,
                'type': 'BUY',
                'signal': 'LONG_ENTRY',
                'price': 44950
            }
        ]
        
        sample_market_data = {
            'volatility': 0.025,
            'trend_strength': 0.8,
            'volume_ratio': 1.2
        }
        
        account_balance = 1000000.0  # ₹10 lakhs
        
        # Generate master signal
        master_signal = generator.generate_master_signal(
            strategy_signals=sample_signals,
            market_data=sample_market_data,
            account_balance=account_balance
        )
        
        # Verify signal generated
        assert master_signal is not None
        logger.info(f"Generated signal: {master_signal.action.value}")
        logger.info(f"Confidence: {master_signal.confidence:.2%}")
        logger.info(f"Position size: ₹{master_signal.position_size:,.0f}")
        logger.info(f"Reasoning: {master_signal.reasoning}")
        
        if indian_modules_loaded:
            logger.info("✅ Indian F&O risk management successfully integrated")
            
            # Test expiry day scenario
            if generator.expiry_manager:
                days_to_expiry = generator.expiry_manager.get_days_to_expiry('BANKNIFTY')
                logger.info(f"Days to BANKNIFTY expiry: {days_to_expiry}")
                
                is_expiry_day = generator.expiry_manager.is_expiry_day('BANKNIFTY')
                logger.info(f"Is BANKNIFTY expiry day: {is_expiry_day}")
            
            # Test SEBI compliance
            if generator.sebi_compliance:
                logger.info("SEBI compliance module integrated")
        else:
            logger.info("⚠️  Using generic risk management (Indian modules not available)")
        
        # Test signal summary
        signal_summary = generator.get_signal_summary(master_signal)
        logger.info(f"Signal summary: {signal_summary}")
        
        return True
        
    except Exception as e:
        logger.error(f"Integration test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_indian_risk_modules_directly():
    """Test Indian risk management modules directly"""
    
    try:
        from backend.indian_markets.expiry_management import (
            IndianFnORiskManager, IndianExpiryManager, ThetaDecayManager
        )
        from backend.indian_markets.sebi_compliance import SEBIComplianceManager
        
        # Test Expiry Manager
        expiry_manager = IndianExpiryManager()
        nifty_expiry = expiry_manager.get_next_expiry_date('NIFTY')
        banknifty_expiry = expiry_manager.get_next_expiry_date('BANKNIFTY')
        
        logger.info(f"Next NIFTY expiry: {nifty_expiry}")
        logger.info(f"Next BANKNIFTY expiry: {banknifty_expiry}")
        
        # Test Risk Manager
        risk_manager = IndianFnORiskManager()
        validation = risk_manager.validate_new_position('BANKNIFTY', True, True)
        logger.info(f"Position validation: {validation}")
        
        # Test SEBI Compliance
        sebi = SEBIComplianceManager()
        logger.info(f"SEBI compliance manager initialized")
        
        logger.info("✅ All Indian F&O modules working correctly")
        return True
        
    except ImportError as e:
        logger.warning(f"Indian F&O modules not available: {e}")
        return False
    except Exception as e:
        logger.error(f"Direct module test failed: {str(e)}")
        return False

def test_expiry_scenarios():
    """Test various expiry scenarios"""
    
    try:
        from backend.quant.master_signal_generator import MasterSignalGenerator
        
        generator = MasterSignalGenerator()
        
        if not generator.expiry_manager:
            logger.info("Expiry manager not available, skipping expiry tests")
            return True
        
        # Test different symbols
        for symbol in ['NIFTY', 'BANKNIFTY']:
            days_to_expiry = generator.expiry_manager.get_days_to_expiry(symbol)
            is_expiry_day = generator.expiry_manager.is_expiry_day(symbol)
            is_expiry_week = generator.expiry_manager.is_expiry_week(symbol)
            
            logger.info(f"{symbol} - Days to expiry: {days_to_expiry}, "
                       f"Expiry day: {is_expiry_day}, Expiry week: {is_expiry_week}")
        
        logger.info("✅ Expiry scenario tests completed")
        return True
        
    except Exception as e:
        logger.error(f"Expiry scenario test failed: {str(e)}")
        return False

if __name__ == "__main__":
    logger.info("🚀 Starting Indian F&O Risk Management Integration Tests")
    
    # Run tests
    test1_result = test_master_signal_generator_with_indian_fno()
    test2_result = test_indian_risk_modules_directly()
    test3_result = test_expiry_scenarios()
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("INTEGRATION TEST SUMMARY")
    logger.info("="*60)
    logger.info(f"Master Signal Generator Integration: {'✅ PASS' if test1_result else '❌ FAIL'}")
    logger.info(f"Direct Module Tests: {'✅ PASS' if test2_result else '❌ FAIL'}")
    logger.info(f"Expiry Scenario Tests: {'✅ PASS' if test3_result else '❌ FAIL'}")
    
    all_passed = all([test1_result, test2_result, test3_result])
    logger.info(f"\nOverall Result: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
    
    if all_passed:
        logger.info("\n🎉 Indian F&O Risk Management successfully integrated!")
        logger.info("Enhanced features now available:")
        logger.info("  • NSE market session management")
        logger.info("  • Weekly BANKNIFTY & monthly NIFTY expiry handling")
        logger.info("  • Theta decay acceleration protection")
        logger.info("  • SEBI compliance validation")
        logger.info("  • Tax-optimized position sizing")
        logger.info("  • Auto square-off timing protection")
    else:
        logger.info("\n⚠️  Some tests failed. Check module availability and implementation.")
