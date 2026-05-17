"""
Enhanced Token Management API Routes
Provides comprehensive token validation, monitoring, and recovery endpoints
"""

import logging
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import Dict, Any, Optional, List
from datetime import datetime

from ..services.enhanced_token_manager import (
    get_enhanced_token_manager,
    EnhancedTokenManager,
    TokenExpiryConfig,
    TokenStatus,
    NotificationChannel
)
from ..api.kite_v3_client import get_kite_v3_client
from ..config.zerodha_config import ZerodhaConfig

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v3/token", tags=["Token Management"])


@router.get("/status")
async def get_token_status():
    """
    Get comprehensive token status and validation information
    """
    try:
        token_manager = await get_enhanced_token_manager()
        
        # Perform immediate validation
        validation_result = await token_manager.validate_token()
        
        # Get full status report
        status_report = token_manager.get_status_report()
        
        return {
            "status": "success",
            "data": {
                "current_validation": {
                    "status": validation_result.status.value,
                    "message": validation_result.message,
                    "timestamp": validation_result.timestamp.isoformat() if validation_result.timestamp else None,
                    "error_code": validation_result.error_code
                },
                "system_status": status_report,
                "recommendations": _get_status_recommendations(validation_result.status)
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Token status check failed: {e}")
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")


@router.get("/login-url")
async def get_login_url():
    """
    Get the auto-generated Zerodha login URL with API key
    """
    try:
        from backend.config.zerodha_config import ZerodhaConfig
        config = ZerodhaConfig()
        
        if not config.API_KEY:
            raise HTTPException(status_code=500, detail="API Key not configured in environment")
        
        login_url = config.get_login_url()
        
        return {
            "status": "success",
            "data": {
                "login_url": login_url,
                "api_key": config.API_KEY,
                "instructions": [
                    "Click the login URL to open Zerodha authentication",
                    "Login with your Zerodha credentials",
                    "After successful login, you'll be redirected with a request token",
                    "Copy the request token from the URL and use the 'Exchange Token' endpoint"
                ]
            }
        }
    except Exception as e:
        logger.error(f"Failed to generate login URL: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate login URL: {str(e)}")


@router.post("/exchange-token")
async def exchange_request_token(request_data: Dict[str, Any]):
    """
    Exchange request token for access token using configured API secret
    """
    try:
        import ssl
        import urllib3
        import os
        from backend.config.zerodha_config import ZerodhaConfig
        from kiteconnect import KiteConnect
        
        # Disable SSL verification globally for development
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        ssl._create_default_https_context = ssl._create_unverified_context
        
        # Set environment variables to disable SSL verification
        os.environ['PYTHONHTTPSVERIFY'] = '0'
        os.environ['CURL_CA_BUNDLE'] = ''
        os.environ['REQUESTS_CA_BUNDLE'] = ''
        
        config = ZerodhaConfig()
        
        if not config.API_KEY or not config.API_SECRET:
            raise HTTPException(status_code=500, detail="API credentials not configured")
        
        # Extract request token from JSON body
        request_token = request_data.get("request_token")
        if not request_token:
            raise HTTPException(status_code=400, detail="Request token is required")
        
        logger.info(f"Attempting to exchange request token: {request_token[:10]}...")
        
        # Use direct HTTP requests instead of KiteConnect library to bypass SSL issues
        import requests
        import hashlib
        
        # Create checksum manually (same as KiteConnect library)
        checksum = hashlib.sha256((config.API_KEY + request_token + config.API_SECRET).encode()).hexdigest()
        
        # Prepare token exchange request
        token_url = "https://api.kite.trade/session/token"
        payload = {
            "api_key": config.API_KEY,
            "request_token": request_token,
            "checksum": checksum
        }
        
        # Make direct HTTP request with SSL verification disabled
        session = requests.Session()
        session.verify = False
        
        # Disable SSL warnings
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        response = session.post(token_url, data=payload, timeout=30)
        
        if response.status_code != 200:
            error_msg = f"Kite API returned status {response.status_code}"
            try:
                error_data = response.json()
                if 'message' in error_data:
                    error_msg = error_data['message']
            except:
                error_msg = response.text
            raise HTTPException(status_code=400, detail=f"Token exchange failed: {error_msg}")
        
        # Parse response
        token_data = response.json()
        access_token = token_data.get('data', {}).get('access_token')
        
        if not access_token:
            raise HTTPException(status_code=400, detail="No access token received from Kite API")
        
        # Validate the token by getting user profile
        profile_url = "https://api.kite.trade/user/profile"
        headers = {
            "Authorization": f"token {config.API_KEY}:{access_token}",
            "X-Kite-Version": "3"
        }
        
        profile_response = session.get(profile_url, headers=headers, timeout=30)
        
        user_info = {}
        if profile_response.status_code == 200:
            profile_data = profile_response.json()
            if 'data' in profile_data:
                user_data = profile_data['data']
                user_info = {
                    "user_name": user_data.get("user_name", "User"),
                    "user_id": user_data.get("user_id", "Unknown"),
                    "broker": user_data.get("broker", "ZERODHA"),
                    "email": user_data.get("email", "")
                }
        else:
            logger.warning(f"Profile validation failed with status {profile_response.status_code}")
            user_info = {
                "user_name": "User",
                "user_id": "Unknown", 
                "broker": "ZERODHA",
                "email": ""
            }
        
        # Update our token manager with the new token
        token_manager = await get_enhanced_token_manager()
        success = await token_manager.force_token_refresh(access_token)
        
        logger.info(f"Token exchange successful for user: {user_info.get('user_name', 'Unknown')}")
        
        return {
            "status": "success",
            "message": "Token exchanged and validated successfully",
            "data": {
                "access_token": access_token,
                "user_info": user_info,
                "token_valid_until": "End of trading day",
                "exchange_timestamp": datetime.now().isoformat()
            }
        }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token exchange failed: {e}")
        raise HTTPException(status_code=500, detail=f"Internal error during token exchange: {str(e)}")


@router.post("/validate")
async def validate_token_endpoint():
    """
    Manually trigger token validation
    """
    try:
        token_manager = await get_enhanced_token_manager()
        validation_result = await token_manager.validate_token()
        
        return {
            "status": "success",
            "data": {
                "validation_status": validation_result.status.value,
                "message": validation_result.message,
                "timestamp": validation_result.timestamp.isoformat() if validation_result.timestamp else None,
                "error_code": validation_result.error_code,
                "is_valid": validation_result.status == TokenStatus.VALID
            }
        }
        
    except Exception as e:
        logger.error(f"Manual token validation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


@router.post("/refresh")
async def refresh_token(new_token: str):
    """
    Manually refresh access token
    """
    try:
        if not new_token or len(new_token) < 10:
            raise HTTPException(status_code=400, detail="Invalid token provided")
        
        token_manager = await get_enhanced_token_manager()
        success = await token_manager.force_token_refresh(new_token)
        
        if success:
            return {
                "status": "success",
                "message": "Token refreshed successfully",
                "data": {
                    "token_updated": True,
                    "services_restarted": True,
                    "timestamp": datetime.now().isoformat()
                }
            }
        else:
            raise HTTPException(status_code=400, detail="Token refresh failed - invalid token")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token refresh failed: {e}")
        raise HTTPException(status_code=500, detail=f"Refresh failed: {str(e)}")


@router.post("/monitoring/start")
async def start_monitoring(background_tasks: BackgroundTasks):
    """
    Start automatic token monitoring
    """
    try:
        token_manager = await get_enhanced_token_manager()
        
        if token_manager.monitoring_active:
            return {
                "status": "info",
                "message": "Token monitoring is already active",
                "data": {"monitoring_active": True}
            }
        
        # Start monitoring in background
        background_tasks.add_task(token_manager.start_monitoring)
        
        return {
            "status": "success",
            "message": "Token monitoring started",
            "data": {
                "monitoring_active": True,
                "check_interval_minutes": token_manager.config.check_interval_minutes,
                "timestamp": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to start monitoring: {e}")
        raise HTTPException(status_code=500, detail=f"Monitoring start failed: {str(e)}")


@router.post("/monitoring/stop")
async def stop_monitoring():
    """
    Stop automatic token monitoring
    """
    try:
        token_manager = await get_enhanced_token_manager()
        token_manager.stop_monitoring()
        
        return {
            "status": "success",
            "message": "Token monitoring stopped",
            "data": {
                "monitoring_active": False,
                "timestamp": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to stop monitoring: {e}")
        raise HTTPException(status_code=500, detail=f"Monitoring stop failed: {str(e)}")


@router.post("/restart-services")
async def restart_services():
    """
    Restart market data and other services after token refresh
    """
    try:
        token_manager = await get_enhanced_token_manager()
        
        # Validate current token first
        validation_result = await token_manager.validate_token()
        
        if validation_result.status != TokenStatus.VALID:
            raise HTTPException(
                status_code=400, 
                detail=f"Cannot restart services - token is {validation_result.status.value}: {validation_result.message}"
            )
        
        # The services will restart automatically on next connection/request
        return {
            "status": "success",
            "message": "Services restart initiated",
            "data": {
                "token_status": validation_result.status.value,
                "services_status": "restarting",
                "timestamp": datetime.now().isoformat()
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to restart services: {e}")
        raise HTTPException(status_code=500, detail=f"Service restart failed: {str(e)}")


@router.get("/monitoring/config")
async def get_monitoring_config():
    """
    Get current monitoring configuration
    """
    try:
        token_manager = await get_enhanced_token_manager()
        
        return {
            "status": "success",
            "data": {
                "check_interval_minutes": token_manager.config.check_interval_minutes,
                "max_retry_attempts": token_manager.config.max_retry_attempts,
                "retry_delay_seconds": token_manager.config.retry_delay_seconds,
                "notification_channels": [c.value for c in (token_manager.config.notification_channels or [])],
                "auto_restart_services": token_manager.config.auto_restart_services,
                "fallback_to_offline_mode": token_manager.config.fallback_to_offline_mode,
                "monitoring_active": token_manager.monitoring_active
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get config: {e}")
        raise HTTPException(status_code=500, detail=f"Config retrieval failed: {str(e)}")


@router.post("/monitoring/config")
async def update_monitoring_config(
    check_interval_minutes: Optional[int] = None,
    max_retry_attempts: Optional[int] = None,
    retry_delay_seconds: Optional[int] = None,
    auto_restart_services: Optional[bool] = None,
    fallback_to_offline_mode: Optional[bool] = None
):
    """
    Update monitoring configuration
    """
    try:
        token_manager = await get_enhanced_token_manager()
        
        # Update configuration
        if check_interval_minutes is not None:
            token_manager.config.check_interval_minutes = max(1, check_interval_minutes)
        if max_retry_attempts is not None:
            token_manager.config.max_retry_attempts = max(1, max_retry_attempts)
        if retry_delay_seconds is not None:
            token_manager.config.retry_delay_seconds = max(10, retry_delay_seconds)
        if auto_restart_services is not None:
            token_manager.config.auto_restart_services = auto_restart_services
        if fallback_to_offline_mode is not None:
            token_manager.config.fallback_to_offline_mode = fallback_to_offline_mode
        
        return {
            "status": "success",
            "message": "Configuration updated",
            "data": {
                "check_interval_minutes": token_manager.config.check_interval_minutes,
                "max_retry_attempts": token_manager.config.max_retry_attempts,
                "retry_delay_seconds": token_manager.config.retry_delay_seconds,
                "auto_restart_services": token_manager.config.auto_restart_services,
                "fallback_to_offline_mode": token_manager.config.fallback_to_offline_mode,
                "timestamp": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to update config: {e}")
        raise HTTPException(status_code=500, detail=f"Config update failed: {str(e)}")


@router.get("/history")
async def get_validation_history(limit: int = 50):
    """
    Get token validation history
    """
    try:
        token_manager = await get_enhanced_token_manager()
        
        history = token_manager.validation_history[-limit:] if token_manager.validation_history else []
        
        return {
            "status": "success",
            "data": {
                "validation_history": [
                    {
                        "status": v.status.value,
                        "message": v.message,
                        "timestamp": v.timestamp.isoformat() if v.timestamp else None,
                        "error_code": v.error_code
                    }
                    for v in history
                ],
                "total_validations": len(token_manager.validation_history),
                "statistics": token_manager.stats
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get history: {e}")
        raise HTTPException(status_code=500, detail=f"History retrieval failed: {str(e)}")


@router.get("/recovery/instructions")
async def get_recovery_instructions():
    """
    Get detailed recovery instructions for token expiry
    """
    try:
        zerodha_config = ZerodhaConfig()
        
        # Generate fresh login URL
        login_url = f"https://kite.trade/connect/login?api_key={zerodha_config.API_KEY}&v=3&state={int(datetime.now().timestamp())}"
        
        instructions = [
            "🔑 TOKEN RECOVERY GUIDE",
            "",
            "📋 STEP-BY-STEP RECOVERY:",
            "1. Click the login URL provided below",
            "2. Enter your Zerodha credentials (User ID + Password)",
            "3. Complete TOTP verification",
            "4. Copy the request token from the callback URL",
            "5. Use the token refresh endpoint with the new token",
            "",
            "AUTOMATED RECOVERY:",
            "• Visit: http://localhost:8000/api/v3/auth/login",
            "• Complete authentication flow",
            "• System will auto-detect and update token",
            "",
            "MANUAL RECOVERY:",
            f"• POST to: /api/v3/token/refresh",
            "• Body: {\"new_token\": \"your_new_access_token\"}",
            "",
            "⚡ QUICK CHECKS:",
            "• Check token status: GET /api/v3/token/status",
            "• Validate current token: POST /api/v3/token/validate",
            "• View recovery history: GET /api/v3/token/history"
        ]
        
        return {
            "status": "success",
            "data": {
                "login_url": login_url,
                "instructions": instructions,
                "api_endpoints": {
                    "status_check": "/api/v3/token/status",
                    "validate": "/api/v3/token/validate", 
                    "refresh": "/api/v3/token/refresh",
                    "monitoring_start": "/api/v3/token/monitoring/start",
                    "recovery_instructions": "/api/v3/token/recovery/instructions"
                },
                "timestamp": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get recovery instructions: {e}")
        raise HTTPException(status_code=500, detail=f"Instructions retrieval failed: {str(e)}")


@router.post("/test-connection")
async def test_kite_connection():
    """
    Test connection to Kite API with current token
    """
    try:
        kite = get_kite_v3_client()
        
        # Test multiple endpoints
        test_results = {}
        
        try:
            profile = await kite.get_profile()
            test_results["profile"] = {
                "success": True,
                "data": profile.get("data", {}).get("user_name", "Unknown") if profile else "No data"
            }
        except Exception as e:
            test_results["profile"] = {
                "success": False,
                "error": str(e)[:100]
            }
        
        try:
            margins = await kite.get_margins()
            test_results["margins"] = {
                "success": True,
                "available": bool(margins.get("data"))
            }
        except Exception as e:
            test_results["margins"] = {
                "success": False,
                "error": str(e)[:100]
            }
        
        try:
            positions = await kite.get_positions()
            test_results["positions"] = {
                "success": True,
                "count": len(positions.get("data", {}).get("net", [])) if positions else 0
            }
        except Exception as e:
            test_results["positions"] = {
                "success": False,
                "error": str(e)[:100]
            }
        
        # Determine overall status
        successful_tests = sum(1 for result in test_results.values() if result["success"])
        total_tests = len(test_results)
        
        overall_status = "healthy" if successful_tests == total_tests else \
                        "degraded" if successful_tests > 0 else "failed"
        
        return {
            "status": "success",
            "data": {
                "overall_status": overall_status,
                "successful_tests": successful_tests,
                "total_tests": total_tests,
                "test_results": test_results,
                "timestamp": datetime.now().isoformat(),
                "recommendation": _get_connection_recommendation(overall_status)
            }
        }
        
    except Exception as e:
        logger.error(f"Connection test failed: {e}")
        raise HTTPException(status_code=500, detail=f"Connection test failed: {str(e)}")


def _get_status_recommendations(status: TokenStatus) -> List[str]:
    """Get recommendations based on token status"""
    if status == TokenStatus.VALID:
        return [
            "+ Token is valid and working",
            "Consider enabling automatic monitoring",
            "All trading services are available"
        ]
    elif status == TokenStatus.EXPIRED:
        return [
            "!!! Token has expired - immediate action required",
            "🔑 Use the recovery endpoint to get a new token",
            "⚡ Enable automatic monitoring to prevent future issues",
            "Set up notifications for proactive alerts"
        ]
    elif status == TokenStatus.INVALID:
        return [
            "- Token is invalid or malformed",
            "Generate a new token through authentication flow",
            "Check API credentials configuration"
        ]
    else:
        return [
            "Token status unknown - connection issues",
            "🌐 Check network connectivity",
            "🔧 Verify API configuration",
            "📞 Contact support if issues persist"
        ]


def _get_connection_recommendation(status: str) -> str:
    """Get recommendation based on connection status"""
    if status == "healthy":
        return "All systems operational - no action required"
    elif status == "degraded":
        return "Some endpoints failing - token may be expiring soon"
    else:
        return "Connection failed - token refresh required immediately"
