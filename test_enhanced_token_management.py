"""
Test Enhanced Token Management System
Comprehensive testing for token expiry detection and handling
"""

import asyncio
import logging
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent / "backend"
sys.path.append(str(backend_dir))

from services.enhanced_token_manager import (
    EnhancedTokenManager,
    TokenExpiryConfig,
    TokenStatus,
    NotificationChannel,
    get_enhanced_token_manager
)
from api.kite_v3_client import KiteV3Config, initialize_kite_v3_client
from config.zerodha_config import ZerodhaConfig

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f'logs/token_test_{datetime.now().strftime("%Y%m%d")}.log')
    ]
)

logger = logging.getLogger(__name__)


class TokenManagementTester:
    """
    Comprehensive tester for token management functionality
    """
    
    def __init__(self):
        self.test_results = {}
        self.failed_tests = []
        
    async def run_all_tests(self):
        """
        Run all token management tests
        """
        logger.info("🧪 Starting Enhanced Token Management System Tests")
        logger.info("=" * 80)
        
        # Test configuration
        await self.test_configuration()
        
        # Test token validation
        await self.test_token_validation()
        
        # Test expiry handling
        await self.test_expiry_handling()
        
        # Test notifications
        await self.test_notifications()
        
        # Test recovery mechanisms
        await self.test_recovery_mechanisms()
        
        # Test monitoring
        await self.test_monitoring()
        
        # Generate test report
        self.generate_test_report()
        
        logger.info("🧪 All tests completed")
        logger.info("=" * 80)
    
    async def test_configuration(self):
        """
        Test configuration and initialization
        """
        logger.info("🔧 Testing Configuration...")
        
        try:
            # Test default configuration
            config = TokenExpiryConfig()
            assert config.check_interval_minutes == 30
            assert config.fallback_to_offline_mode == True
            self.test_results['config_default'] = True
            logger.info("  ✅ Default configuration")
            
            # Test custom configuration
            custom_config = TokenExpiryConfig(
                check_interval_minutes=15,
                notification_channels=[NotificationChannel.CONSOLE, NotificationChannel.FILE],
                fallback_to_offline_mode=False
            )
            assert custom_config.check_interval_minutes == 15
            assert len(custom_config.notification_channels) == 2
            self.test_results['config_custom'] = True
            logger.info("  ✅ Custom configuration")
            
            # Test token manager initialization
            token_manager = await get_enhanced_token_manager(custom_config)
            assert token_manager is not None
            assert token_manager.config.check_interval_minutes == 15
            self.test_results['manager_init'] = True
            logger.info("  ✅ Token manager initialization")
            
        except Exception as e:
            logger.error(f"  ❌ Configuration test failed: {e}")
            self.failed_tests.append(f"Configuration: {str(e)}")
            self.test_results['config'] = False
    
    async def test_token_validation(self):
        """
        Test token validation functionality
        """
        logger.info("🔍 Testing Token Validation...")
        
        try:
            token_manager = await get_enhanced_token_manager()
            
            # Test validation with current token
            validation_result = await token_manager.validate_token()
            assert validation_result is not None
            assert hasattr(validation_result, 'status')
            assert hasattr(validation_result, 'message')
            self.test_results['validation_basic'] = True
            logger.info(f"  ✅ Basic validation - Status: {validation_result.status.value}")
            
            # Test validation history tracking
            history_count_before = len(token_manager.validation_history)
            await token_manager.validate_token()
            history_count_after = len(token_manager.validation_history)
            assert history_count_after > history_count_before
            self.test_results['validation_history'] = True
            logger.info("  ✅ Validation history tracking")
            
            # Test statistics tracking
            assert token_manager.stats['total_validations'] > 0
            self.test_results['validation_stats'] = True
            logger.info("  ✅ Statistics tracking")
            
        except Exception as e:
            logger.error(f"  ❌ Token validation test failed: {e}")
            self.failed_tests.append(f"Token Validation: {str(e)}")
            self.test_results['validation'] = False
    
    async def test_expiry_handling(self):
        """
        Test token expiry handling
        """
        logger.info("🚨 Testing Expiry Handling...")
        
        try:
            token_manager = await get_enhanced_token_manager()
            
            # Create mock expiry result
            from services.enhanced_token_manager import TokenValidationResult
            mock_expiry = TokenValidationResult(
                status=TokenStatus.EXPIRED,
                message="Mock token expiry for testing",
                error_code="TEST_EXPIRY"
            )
            
            # Test expiry handling
            result = await token_manager.handle_token_expiry(mock_expiry)
            assert result is not None
            assert 'login_url' in result
            assert 'instructions' in result
            self.test_results['expiry_handling'] = True
            logger.info("  ✅ Expiry handling")
            
            # Test recovery instructions generation
            instructions = token_manager._get_recovery_instructions()
            assert len(instructions) > 0
            assert any("TOKEN RECOVERY" in inst for inst in instructions)
            self.test_results['recovery_instructions'] = True
            logger.info("  ✅ Recovery instructions generation")
            
        except Exception as e:
            logger.error(f"  ❌ Expiry handling test failed: {e}")
            self.failed_tests.append(f"Expiry Handling: {str(e)}")
            self.test_results['expiry'] = False
    
    async def test_notifications(self):
        """
        Test notification system
        """
        logger.info("📢 Testing Notifications...")
        
        try:
            token_manager = await get_enhanced_token_manager()
            
            # Test console notification
            notification_data = {
                "timestamp": datetime.now().isoformat(),
                "status": "test",
                "message": "Test notification",
                "system": "Test System"
            }
            
            await token_manager._notify_console(notification_data)
            self.test_results['notify_console'] = True
            logger.info("  ✅ Console notification")
            
            # Test file notification
            await token_manager._notify_file(notification_data)
            
            # Check if file was created
            alert_file = Path("logs/token_alerts.json")
            assert alert_file.exists()
            self.test_results['notify_file'] = True
            logger.info("  ✅ File notification")
            
        except Exception as e:
            logger.error(f"  ❌ Notification test failed: {e}")
            self.failed_tests.append(f"Notifications: {str(e)}")
            self.test_results['notifications'] = False
    
    async def test_recovery_mechanisms(self):
        """
        Test token recovery mechanisms
        """
        logger.info("🔄 Testing Recovery Mechanisms...")
        
        try:
            token_manager = await get_enhanced_token_manager()
            
            # Test login URL generation
            login_url = await token_manager._generate_fresh_login_url()
            assert "kite.trade" in login_url
            assert "api_key" in login_url
            self.test_results['login_url_generation'] = True
            logger.info("  ✅ Login URL generation")
            
            # Test offline mode switching
            await token_manager._switch_to_offline_mode()
            
            # Check if status file was created
            status_file = Path("logs/system_status.json")
            assert status_file.exists()
            self.test_results['offline_mode'] = True
            logger.info("  ✅ Offline mode switching")
            
            # Test online mode switching
            await token_manager._switch_to_online_mode()
            self.test_results['online_mode'] = True
            logger.info("  ✅ Online mode switching")
            
        except Exception as e:
            logger.error(f"  ❌ Recovery mechanisms test failed: {e}")
            self.failed_tests.append(f"Recovery Mechanisms: {str(e)}")
            self.test_results['recovery'] = False
    
    async def test_monitoring(self):
        """
        Test monitoring functionality
        """
        logger.info("👁️ Testing Monitoring...")
        
        try:
            token_manager = await get_enhanced_token_manager()
            
            # Test monitoring state
            assert not token_manager.monitoring_active
            self.test_results['monitoring_state'] = True
            logger.info("  ✅ Monitoring state tracking")
            
            # Test status report generation
            status_report = token_manager.get_status_report()
            assert 'monitoring_active' in status_report
            assert 'statistics' in status_report
            assert 'configuration' in status_report
            self.test_results['status_report'] = True
            logger.info("  ✅ Status report generation")
            
            # Test configuration updates
            original_interval = token_manager.config.check_interval_minutes
            token_manager.config.check_interval_minutes = 45
            assert token_manager.config.check_interval_minutes == 45
            token_manager.config.check_interval_minutes = original_interval
            self.test_results['config_updates'] = True
            logger.info("  ✅ Configuration updates")
            
        except Exception as e:
            logger.error(f"  ❌ Monitoring test failed: {e}")
            self.failed_tests.append(f"Monitoring: {str(e)}")
            self.test_results['monitoring'] = False
    
    def generate_test_report(self):
        """
        Generate comprehensive test report
        """
        logger.info("\n📊 TEST REPORT")
        logger.info("=" * 50)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {len(self.failed_tests)}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\n✅ PASSED TESTS:")
        for test_name, result in self.test_results.items():
            if result:
                logger.info(f"  • {test_name}")
        
        if self.failed_tests:
            logger.info("\n❌ FAILED TESTS:")
            for failure in self.failed_tests:
                logger.info(f"  • {failure}")
        
        logger.info("\n🎯 RECOMMENDATIONS:")
        if passed_tests == total_tests:
            logger.info("  ✅ All tests passed! Token management system is ready for production.")
            logger.info("  🔄 Consider enabling automatic monitoring.")
            logger.info("  📱 Set up notification channels for alerts.")
        else:
            logger.info("  ⚠️ Some tests failed. Review the implementation before production use.")
            logger.info("  🔧 Fix failed components before enabling automatic features.")
        
        # Save report to file
        report_file = Path("logs") / f"token_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, 'w') as f:
            f.write(f"Enhanced Token Management System Test Report\n")
            f.write(f"Generated: {datetime.now().isoformat()}\n")
            f.write(f"Total Tests: {total_tests}\n")
            f.write(f"Passed: {passed_tests}\n")
            f.write(f"Failed: {len(self.failed_tests)}\n")
            f.write(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%\n\n")
            
            f.write("Test Results:\n")
            for test_name, result in self.test_results.items():
                status = "PASS" if result else "FAIL"
                f.write(f"  {test_name}: {status}\n")
            
            if self.failed_tests:
                f.write("\nFailed Tests:\n")
                for failure in self.failed_tests:
                    f.write(f"  - {failure}\n")
        
        logger.info(f"\n📄 Detailed report saved to: {report_file}")


async def main():
    """
    Main test function
    """
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    # Initialize test environment
    logger.info("🚀 Initializing test environment...")
    
    try:
        # Initialize Zerodha config (this will load from environment)
        zerodha_config = ZerodhaConfig()
        
        # Initialize Kite client (even if token is invalid)
        kite_config = KiteV3Config(
            api_key=zerodha_config.API_KEY or "test_api_key",
            api_secret=zerodha_config.API_SECRET or "test_api_secret",
            access_token=zerodha_config.ACCESS_TOKEN or "test_access_token"
        )
        
        initialize_kite_v3_client(kite_config)
        
        logger.info("✅ Test environment initialized")
        
        # Run tests
        tester = TokenManagementTester()
        await tester.run_all_tests()
        
    except Exception as e:
        logger.error(f"❌ Test initialization failed: {e}")
        logger.error("💡 Make sure to set up your environment variables for full testing")
        
        # Run basic tests anyway
        tester = TokenManagementTester()
        await tester.test_configuration()


if __name__ == "__main__":
    asyncio.run(main())
