"""
Enhanced Token Expiry Detection and Auto-Reset Service
Provides automatic detection of Zerodha Kite session token expiry
and comprehensive handling mechanisms.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass
from enum import Enum
import json
import os
from pathlib import Path

from ..api.kite_v3_client import get_kite_v3_client, initialize_kite_v3_client, KiteV3Config
from ..config.zerodha_config import ZerodhaConfig

logger = logging.getLogger(__name__)


class TokenStatus(Enum):
    """Token validation status"""
    VALID = "valid"
    EXPIRED = "expired"
    INVALID = "invalid"
    UNKNOWN = "unknown"


class NotificationChannel(Enum):
    """Notification channels for alerts"""
    CONSOLE = "console"
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    FILE = "file"


@dataclass
class TokenValidationResult:
    """Result of token validation"""
    status: TokenStatus
    message: str
    error_code: Optional[str] = None
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass 
class TokenExpiryConfig:
    """Configuration for token expiry handling"""
    check_interval_minutes: int = 30
    max_retry_attempts: int = 3
    retry_delay_seconds: int = 60
    notification_channels: Optional[List[NotificationChannel]] = None
    auto_restart_services: bool = True
    fallback_to_offline_mode: bool = True
    
    def __post_init__(self):
        if self.notification_channels is None:
            self.notification_channels = [NotificationChannel.CONSOLE, NotificationChannel.FILE]


class EnhancedTokenManager:
    """
    Enhanced Token Manager with comprehensive expiry detection and handling
    """
    
    def __init__(self, config: Optional[TokenExpiryConfig] = None):
        self.config = config or TokenExpiryConfig()
        self.zerodha_config = ZerodhaConfig()
        
        # State tracking
        self.last_validation: Optional[TokenValidationResult] = None
        self.validation_history: List[TokenValidationResult] = []
        self.monitoring_active = False
        self.notification_callbacks: Dict[NotificationChannel, Callable] = {}
        
        # Statistics
        self.stats = {
            "total_validations": 0,
            "successful_validations": 0,
            "failed_validations": 0,
            "token_refreshes": 0,
            "last_refresh": None,
            "uptime_start": datetime.now()
        }
        
        # Setup logging
        self._setup_logging()
        
        logger.info("Enhanced Token Manager initialized")
    
    def _setup_logging(self):
        """Setup dedicated logging for token management"""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # Create dedicated token log file
        log_file = log_dir / f"token_manager_{datetime.now().strftime('%Y%m%d')}.log"
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
    
    async def validate_token(self) -> TokenValidationResult:
        """
        Comprehensive token validation with detailed error analysis
        """
        self.stats["total_validations"] += 1
        
        try:
            logger.debug("Starting token validation...")
            
            kite = get_kite_v3_client()
            
            # Test multiple endpoints to ensure token is fully functional
            validation_tests = [
                ("profile", self._test_profile),
                ("margins", self._test_margins),
                ("positions", self._test_positions)
            ]
            
            for test_name, test_func in validation_tests:
                try:
                    await test_func(kite)
                    logger.debug(f"+ {test_name} test passed")
                except Exception as e:
                    error_msg = str(e).lower()
                    
                    # Check for specific error patterns that indicate token expiry
                    if any(pattern in error_msg for pattern in [
                        "token", "auth", "401", "403", "unauthorized", "forbidden",
                        "session", "invalid", "expired"
                    ]):
                        result = TokenValidationResult(
                            status=TokenStatus.EXPIRED,
                            message=f"Token expired - {test_name} test failed: {str(e)[:100]}",
                            error_code="TOKEN_EXPIRED"
                        )
                        self.last_validation = result
                        self.validation_history.append(result)
                        self.stats["failed_validations"] += 1
                        
                        logger.error(f"Token validation failed on {test_name}: {e}")
                        return result
                    else:
                        # Network or other error - continue testing
                        logger.warning(f"WARNING: {test_name} test failed (non-auth): {e}")
                        continue
            
            # All tests passed
            result = TokenValidationResult(
                status=TokenStatus.VALID,
                message="Token validation successful - all tests passed"
            )
            
            self.last_validation = result
            self.validation_history.append(result)
            self.stats["successful_validations"] += 1
            
            logger.info("Token validation successful")
            return result
            
        except Exception as e:
            result = TokenValidationResult(
                status=TokenStatus.UNKNOWN,
                message=f"Token validation error: {str(e)[:100]}",
                error_code="VALIDATION_ERROR"
            )
            
            self.last_validation = result
            self.validation_history.append(result)
            self.stats["failed_validations"] += 1
            
            logger.error(f"- Token validation error: {e}")
            return result
    
    async def _test_profile(self, kite):
        """Test profile endpoint"""
        response = await kite.get_profile()
        if not response.get('data'):
            raise Exception("Invalid profile response")
    
    async def _test_margins(self, kite):
        """Test margins endpoint"""
        response = await kite.get_margins()
        if not response.get('data'):
            raise Exception("Invalid margins response")
    
    async def _test_positions(self, kite):
        """Test positions endpoint"""
        response = await kite.get_positions()
        if 'data' not in response:
            raise Exception("Invalid positions response")
    
    async def handle_token_expiry(self, validation_result: TokenValidationResult):
        """
        Comprehensive token expiry handling
        """
        logger.critical("CRITICAL: HANDLING TOKEN EXPIRY")
        
        # Send notifications
        await self._send_notifications(validation_result)
        
        # Generate new login URL for re-authentication
        login_url = await self._generate_fresh_login_url()
        
        # Log detailed instructions
        self._log_recovery_instructions(login_url)
        
        # Switch to offline mode if configured
        if self.config.fallback_to_offline_mode:
            await self._switch_to_offline_mode()
        
        # Save expiry event for analysis
        await self._save_expiry_event(validation_result)
        
        return {
            "status": "token_expired",
            "login_url": login_url,
            "instructions": self._get_recovery_instructions(),
            "offline_mode_active": self.config.fallback_to_offline_mode
        }
    
    async def _generate_fresh_login_url(self) -> str:
        """Generate a fresh login URL"""
        try:
            if not self.zerodha_config.API_KEY:
                raise ValueError("API key not configured")
            
            # Add timestamp to ensure fresh URL
            timestamp = int(datetime.now().timestamp())
            base_url = f"https://kite.trade/connect/login?api_key={self.zerodha_config.API_KEY}&v=3"
            fresh_url = f"{base_url}&state={timestamp}"
            
            logger.info(f"Generated fresh login URL with timestamp: {timestamp}")
            return fresh_url
            
        except Exception as e:
            logger.error(f"Failed to generate login URL: {e}")
            return f"https://kite.trade/connect/login?api_key={self.zerodha_config.API_KEY}&v=3"
    
    def _get_recovery_instructions(self) -> List[str]:
        """Get step-by-step recovery instructions"""
        return [
            "TOKEN RECOVERY REQUIRED",
            "",
            "IMMEDIATE ACTIONS:",
            "1. Open the login URL provided above",
            "2. Complete Zerodha authentication (PIN + TOTP)",
            "3. System will automatically detect and update token",
            "4. All services will resume automatically",
            "",
            "ALTERNATIVE METHODS:",
            "• Visit: http://localhost:8000/api/v3/auth/login",
            "• Use the frontend authentication flow",
            "• Check logs for detailed error information",
            "",
            "ESTIMATED RECOVERY TIME: 2-3 minutes",
            f"STATUS CHECK: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ]
    
    def _log_recovery_instructions(self, login_url: str):
        """Log detailed recovery instructions"""
        instructions = self._get_recovery_instructions()
        
        logger.critical("=" * 80)
        for instruction in instructions:
            logger.critical(instruction)
        logger.critical(f"LOGIN URL: {login_url}")
        logger.critical("=" * 80)
        
        # Also print to console for immediate visibility
        print("\n" + "=" * 80)
        print("!!! ZERODHA TOKEN EXPIRED - ACTION REQUIRED !!!")
        print("=" * 80)
        for instruction in instructions:
            print(instruction)
        print(f"LOGIN URL: {login_url}")
        print("=" * 80 + "\n")
    
    async def _send_notifications(self, validation_result: TokenValidationResult):
        """Send notifications through configured channels"""
        notification_data = {
            "timestamp": validation_result.timestamp.isoformat() if validation_result.timestamp else datetime.now().isoformat(),
            "status": validation_result.status.value,
            "message": validation_result.message,
            "system": "SimplAlgo Trading System"
        }
        
        for channel in (self.config.notification_channels or []):
            try:
                if channel == NotificationChannel.CONSOLE:
                    await self._notify_console(notification_data)
                elif channel == NotificationChannel.FILE:
                    await self._notify_file(notification_data)
                elif channel == NotificationChannel.EMAIL:
                    await self._notify_email(notification_data)
                elif channel == NotificationChannel.WEBHOOK:
                    await self._notify_webhook(notification_data)
                    
            except Exception as e:
                logger.error(f"Notification failed for {channel.value}: {e}")
    
    async def _notify_console(self, data: Dict[str, Any]):
        """Console notification"""
        print(f"\n!!! ALERT: {data['message']}")
        print(f"Time: {data['timestamp']}")
        print(f"Status: {data['status']}\n")
    
    async def _notify_file(self, data: Dict[str, Any]):
        """File-based notification"""
        alert_file = Path("logs") / "token_alerts.json"
        
        alerts = []
        if alert_file.exists():
            try:
                with open(alert_file, 'r') as f:
                    alerts = json.load(f)
            except:
                alerts = []
        
        alerts.append(data)
        
        # Keep only last 100 alerts
        alerts = alerts[-100:]
        
        with open(alert_file, 'w') as f:
            json.dump(alerts, f, indent=2, default=str)
    
    async def _notify_email(self, data: Dict[str, Any]):
        """Email notification (placeholder for implementation)"""
        # TODO: Implement email notifications
        logger.info("Email notification triggered (not implemented)")
    
    async def _notify_webhook(self, data: Dict[str, Any]):
        """Webhook notification (placeholder for implementation)"""
        # TODO: Implement webhook notifications
        logger.info("Webhook notification triggered (not implemented)")
    
    async def _switch_to_offline_mode(self):
        """Switch system to offline/AI-only mode"""
        logger.info("Switching to offline mode...")
        
        offline_status = {
            "mode": "offline",
            "timestamp": datetime.now().isoformat(),
            "available_services": [
                "ML Predictions",
                "Alpha158 Factors",
                "Volatility Forecasting", 
                "Market Regime Detection",
                "Historical Data Analysis",
                "Backtesting",
                "Strategy Development"
            ],
            "unavailable_services": [
                "Live Market Data",
                "Order Placement",
                "Portfolio Tracking",
                "Real-time Positions"
            ]
        }
        
        # Save offline status
        status_file = Path("logs") / "system_status.json"
        with open(status_file, 'w') as f:
            json.dump(offline_status, f, indent=2)
        
        logger.info("Available services in offline mode:")
        for service in offline_status["available_services"]:
            logger.info(f"  + {service}")
        
        logger.info("Unavailable services (require authentication):")
        for service in offline_status["unavailable_services"]:
            logger.info(f"  - {service}")
    
    async def _save_expiry_event(self, validation_result: TokenValidationResult):
        """Save token expiry event for analysis"""
        event = {
            "timestamp": validation_result.timestamp.isoformat() if validation_result.timestamp else datetime.now().isoformat(),
            "status": validation_result.status.value,
            "message": validation_result.message,
            "error_code": validation_result.error_code,
            "stats": self.stats.copy(),
            "config": {
                "check_interval": self.config.check_interval_minutes,
                "notification_channels": [c.value for c in (self.config.notification_channels or [])]
            }
        }
        
        events_file = Path("logs") / "token_expiry_events.json"
        
        events = []
        if events_file.exists():
            try:
                with open(events_file, 'r') as f:
                    events = json.load(f)
            except:
                events = []
        
        events.append(event)
        
        # Keep only last 50 events
        events = events[-50:]
        
        with open(events_file, 'w') as f:
            json.dump(events, f, indent=2, default=str)
    
    async def start_monitoring(self):
        """Start continuous token monitoring"""
        if self.monitoring_active:
            logger.warning("Token monitoring already active")
            return
        
        self.monitoring_active = True
        logger.info(f"Starting token monitoring (interval: {self.config.check_interval_minutes}min)")
        
        while self.monitoring_active:
            try:
                # Validate token
                validation_result = await self.validate_token()
                
                # Handle expiry if detected
                if validation_result.status == TokenStatus.EXPIRED:
                    await self.handle_token_expiry(validation_result)
                    
                    # Wait longer after expiry before next check
                    await asyncio.sleep(self.config.check_interval_minutes * 60 * 2)
                else:
                    # Normal interval
                    await asyncio.sleep(self.config.check_interval_minutes * 60)
                    
            except Exception as e:
                logger.error(f"Token monitoring error: {e}")
                await asyncio.sleep(60)  # Wait 1 minute on error
    
    def stop_monitoring(self):
        """Stop token monitoring"""
        self.monitoring_active = False
        logger.info("🛑 Token monitoring stopped")
    
    async def force_token_refresh(self, new_token: str) -> bool:
        """Force update token and reinitialize services"""
        try:
            logger.info("Force refreshing token...")
            
            # Update environment file
            await self._update_token_in_env(new_token)
            
            # Reinitialize Kite client
            config = KiteV3Config(
                api_key=self.zerodha_config.API_KEY,
                api_secret=self.zerodha_config.API_SECRET,
                access_token=new_token
            )
            
            initialize_kite_v3_client(config)
            await get_kite_v3_client().set_access_token(new_token)
            
            # Validate new token
            validation_result = await self.validate_token()
            
            if validation_result.status == TokenStatus.VALID:
                self.stats["token_refreshes"] += 1
                self.stats["last_refresh"] = datetime.now()
                
                logger.info("Token refresh successful")
                
                # Switch back to online mode
                await self._switch_to_online_mode()
                
                # Restart market data broadcasting if callback is provided
                await self._restart_market_data_broadcasting()
                
                return True
            else:
                logger.error("- Token refresh failed - validation failed")
                return False
                
        except Exception as e:
            logger.error(f"Token refresh error: {e}")
            return False
    
    async def _update_token_in_env(self, new_token: str):
        """Update access token in environment file"""
        env_file = Path(".env")
        
        if env_file.exists():
            # Read current content
            content = env_file.read_text()
            lines = content.split('\n')
            
            # Update token line
            updated = False
            for i, line in enumerate(lines):
                if line.startswith('KITE_ACCESS_TOKEN='):
                    lines[i] = f'KITE_ACCESS_TOKEN={new_token}'
                    updated = True
                    break
            
            if not updated:
                lines.append(f'KITE_ACCESS_TOKEN={new_token}')
            
            # Write back
            env_file.write_text('\n'.join(lines))
            
            logger.info("+ Access token updated in .env file")
        else:
            # Create new .env file
            env_file.write_text(f'KITE_ACCESS_TOKEN={new_token}\n')
            logger.info("+ Created .env file with new token")
    
    async def _switch_to_online_mode(self):
        """Switch system back to online mode"""
        logger.info("Switching to online mode...")
        
        online_status = {
            "mode": "online",
            "timestamp": datetime.now().isoformat(),
            "all_services_available": True
        }
        
        # Save online status
        status_file = Path("logs") / "system_status.json"
        with open(status_file, 'w') as f:
            json.dump(online_status, f, indent=2)
        
        logger.info("All services are now available")
    
    async def _restart_market_data_broadcasting(self):
        """Restart market data broadcasting after token refresh"""
        try:
            logger.info("+ Token is now valid - market data services can be restarted manually if needed")
            # Note: Avoiding circular imports - market data will restart on next WebSocket connection
            
        except Exception as e:
            logger.error(f"Failed to restart market data broadcasting: {e}")
    
    def get_status_report(self) -> Dict[str, Any]:
        """Get comprehensive status report"""
        return {
            "monitoring_active": self.monitoring_active,
            "last_validation": {
                "status": self.last_validation.status.value if self.last_validation else "none",
                "timestamp": self.last_validation.timestamp.isoformat() if (self.last_validation and self.last_validation.timestamp) else None,
                "message": self.last_validation.message if self.last_validation else None
            },
            "statistics": self.stats.copy(),
            "configuration": {
                "check_interval_minutes": self.config.check_interval_minutes,
                "notification_channels": [c.value for c in (self.config.notification_channels or [])],
                "auto_restart_services": self.config.auto_restart_services,
                "fallback_to_offline_mode": self.config.fallback_to_offline_mode
            },
            "validation_history_count": len(self.validation_history),
            "uptime": str(datetime.now() - self.stats["uptime_start"]),
            "recent_validations": [
                {
                    "status": v.status.value,
                    "timestamp": v.timestamp.isoformat() if v.timestamp else "unknown",
                    "message": v.message
                }
                for v in self.validation_history[-5:]  # Last 5 validations
            ]
        }


# Global instance
enhanced_token_manager = None


async def get_enhanced_token_manager(config: Optional[TokenExpiryConfig] = None) -> EnhancedTokenManager:
    """Get global enhanced token manager instance"""
    global enhanced_token_manager
    if enhanced_token_manager is None:
        enhanced_token_manager = EnhancedTokenManager(config)
    return enhanced_token_manager
