"""
Enhanced Token Management Demo
Demonstrates how the enhanced system handles token expiry
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.append(str(backend_path))

from services.enhanced_token_manager import (
    get_enhanced_token_manager,
    TokenExpiryConfig,
    NotificationChannel,
    TokenStatus
)
from api.kite_v3_client import initialize_kite_v3_client, KiteV3Config
from config.zerodha_config import ZerodhaConfig

async def demo_enhanced_token_management():
    """
    Demonstrate enhanced token management capabilities
    """
    print("🚀 Enhanced Token Management Demo")
    print("=" * 50)
    
    try:
        # Initialize configuration
        config = TokenExpiryConfig(
            check_interval_minutes=5,  # Check every 5 minutes for demo
            notification_channels=[
                NotificationChannel.CONSOLE,
                NotificationChannel.FILE
            ],
            fallback_to_offline_mode=True
        )
        
        # Initialize Zerodha config and Kite client
        zerodha_config = ZerodhaConfig()
        kite_config = KiteV3Config(
            api_key=zerodha_config.API_KEY,
            api_secret=zerodha_config.API_SECRET,
            access_token=zerodha_config.ACCESS_TOKEN
        )
        initialize_kite_v3_client(kite_config)
        
        # Get enhanced token manager
        token_manager = await get_enhanced_token_manager(config)
        
        print(f"✅ Enhanced Token Manager initialized")
        print(f"📊 Configuration:")
        print(f"   - Check interval: {config.check_interval_minutes} minutes")
        print(f"   - Notification channels: {[c.value for c in (config.notification_channels or [])]}")
        print(f"   - Fallback to offline: {config.fallback_to_offline_mode}")
        
        # Test current token status
        print("\n🔍 Testing Current Token Status...")
        validation_result = await token_manager.validate_token()
        
        print(f"📋 Validation Result:")
        print(f"   - Status: {validation_result.status.value}")
        print(f"   - Message: {validation_result.message}")
        print(f"   - Timestamp: {validation_result.timestamp}")
        
        # Demonstrate expiry handling if token is expired
        if validation_result.status == TokenStatus.EXPIRED:
            print("\n🚨 Token Expired - Demonstrating Recovery Process...")
            
            recovery_info = await token_manager.handle_token_expiry(validation_result)
            
            print(f"🔗 Recovery Information:")
            print(f"   - Login URL: {recovery_info['login_url']}")
            print(f"   - Offline Mode: {recovery_info['offline_mode_active']}")
            
            print(f"\n📋 Recovery Instructions:")
            for instruction in recovery_info['instructions']:
                print(f"   {instruction}")
        
        # Get comprehensive status report
        print("\n📊 System Status Report:")
        status_report = token_manager.get_status_report()
        
        print(f"🔄 Monitoring Status:")
        print(f"   - Active: {status_report['monitoring_active']}")
        print(f"   - Uptime: {status_report['uptime']}")
        
        print(f"📈 Statistics:")
        stats = status_report['statistics']
        print(f"   - Total validations: {stats['total_validations']}")
        print(f"   - Successful: {stats['successful_validations']}")
        print(f"   - Failed: {stats['failed_validations']}")
        print(f"   - Token refreshes: {stats['token_refreshes']}")
        
        if status_report['recent_validations']:
            print(f"🕒 Recent Validations:")
            for validation in status_report['recent_validations'][-3:]:
                print(f"   - {validation['timestamp']}: {validation['status']} - {validation['message'][:50]}...")
        
        # Demonstrate recovery URL generation
        print(f"\n🔗 Fresh Login URL Generation:")
        login_url = await token_manager._generate_fresh_login_url()
        print(f"   URL: {login_url}")
        
        # Test offline mode functionality
        if validation_result.status == TokenStatus.EXPIRED:
            print(f"\n🤖 Offline Mode Services:")
            await token_manager._switch_to_offline_mode()
            
            # Check if status file was created
            status_file = Path("logs/system_status.json")
            if status_file.exists():
                import json
                with open(status_file, 'r') as f:
                    offline_status = json.load(f)
                
                print(f"✅ Available Services:")
                for service in offline_status.get('available_services', []):
                    print(f"   ✅ {service}")
                
                print(f"❌ Unavailable Services:")
                for service in offline_status.get('unavailable_services', []):
                    print(f"   ❌ {service}")
        
        print(f"\n🎯 Summary:")
        print(f"✅ Enhanced token management system is working correctly")
        print(f"🚨 Current token status: {validation_result.status.value}")
        
        if validation_result.status == TokenStatus.EXPIRED:
            print(f"🔄 To resolve:")
            print(f"   1. Visit the login URL provided above")
            print(f"   2. Complete Zerodha authentication")
            print(f"   3. Use the new token with the refresh endpoint")
            print(f"   4. System will automatically resume full functionality")
        else:
            print(f"✅ No action required - token is working properly")
        
        return status_report
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    result = asyncio.run(demo_enhanced_token_management())
    
    print(f"\n🏁 Demo Complete!")
    if result:
        print(f"✅ Enhanced token management system is ready for use")
        print(f"📖 See ENHANCED_TOKEN_MANAGEMENT_GUIDE.md for detailed usage instructions")
    else:
        print(f"❌ Please check the error messages above and ensure proper configuration")
