"""
Enhanced Token Management Integration
Integrates the enhanced token management system with the main application
"""

import asyncio
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager
from pathlib import Path

from backend.services.enhanced_token_manager import (
    get_enhanced_token_manager,
    TokenExpiryConfig,
    NotificationChannel
)
from backend.api.enhanced_token_routes import router as token_router
from backend.middleware.token_expiry_middleware import create_token_expiry_middleware

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager with enhanced token management
    """
    logger.info("🚀 Starting SimplAlgo with Enhanced Token Management")
    
    # Initialize enhanced token management
    await initialize_enhanced_token_management()
    
    yield
    
    # Cleanup
    logger.info("🛑 Shutting down Enhanced Token Management")
    token_manager = await get_enhanced_token_manager()
    token_manager.stop_monitoring()


async def initialize_enhanced_token_management():
    """
    Initialize enhanced token management system
    """
    try:
        # Create logs directory
        Path("logs").mkdir(exist_ok=True)
        
        # Configure token management
        config = TokenExpiryConfig(
            check_interval_minutes=30,  # Check every 30 minutes
            max_retry_attempts=3,
            retry_delay_seconds=60,
            notification_channels=[
                NotificationChannel.CONSOLE,
                NotificationChannel.FILE
            ],
            auto_restart_services=True,
            fallback_to_offline_mode=True
        )
        
        # Initialize token manager
        token_manager = await get_enhanced_token_manager(config)
        
        # Start monitoring in background
        asyncio.create_task(token_manager.start_monitoring())
        
        logger.info("✅ Enhanced Token Management initialized successfully")
        logger.info(f"📊 Configuration:")
        logger.info(f"  - Check interval: {config.check_interval_minutes} minutes")
        logger.info(f"  - Notification channels: {[c.value for c in (config.notification_channels or [])]}")
        logger.info(f"  - Auto restart services: {config.auto_restart_services}")
        logger.info(f"  - Fallback to offline mode: {config.fallback_to_offline_mode}")
        
        # Perform initial token validation
        validation_result = await token_manager.validate_token()
        if validation_result.status.value == "valid":
            logger.info("✅ Initial token validation successful")
        else:
            logger.warning(f"⚠️ Initial token validation: {validation_result.message}")
            
    except Exception as e:
        logger.error(f"❌ Failed to initialize enhanced token management: {e}")
        raise


def setup_enhanced_token_management(app: FastAPI):
    """
    Setup enhanced token management for FastAPI application
    """
    # Add token expiry middleware
    from backend.middleware.token_expiry_middleware import TokenExpiryMiddleware
    app.add_middleware(TokenExpiryMiddleware, auto_handle_expiry=True)
    
    # Include token management routes
    app.include_router(token_router)
    
    logger.info("🔧 Enhanced token management middleware and routes added")


# Example integration with main application
def create_app_with_enhanced_token_management() -> FastAPI:
    """
    Create FastAPI application with enhanced token management
    """
    app = FastAPI(
        title="SimplAlgo Trading System",
        description="Advanced quantitative trading platform with enhanced token management",
        version="2.0.0",
        lifespan=lifespan
    )
    
    # Setup enhanced token management
    setup_enhanced_token_management(app)
    
    # Add other routes and middleware here
    # app.include_router(your_other_routes)
    
    return app


# Manual testing and validation functions
async def test_token_management_integration():
    """
    Test the token management integration
    """
    logger.info("🧪 Testing Enhanced Token Management Integration")
    
    try:
        # Initialize token management
        await initialize_enhanced_token_management()
        
        # Get token manager
        token_manager = await get_enhanced_token_manager()
        
        # Test validation
        validation_result = await token_manager.validate_token()
        logger.info(f"✅ Token validation: {validation_result.status.value}")
        
        # Test status report
        status = token_manager.get_status_report()
        logger.info(f"📊 Monitoring active: {status['monitoring_active']}")
        logger.info(f"📈 Total validations: {status['statistics']['total_validations']}")
        
        # Test configuration
        config = status['configuration']
        logger.info(f"⚙️ Check interval: {config['check_interval_minutes']} minutes")
        
        logger.info("✅ Integration test completed successfully")
        
    except Exception as e:
        logger.error(f"❌ Integration test failed: {e}")
        raise


if __name__ == "__main__":
    # Manual testing
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    asyncio.run(test_token_management_integration())
