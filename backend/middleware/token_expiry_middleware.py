"""
Token Expiry Detection Middleware
Automatically detects and handles token expiry in API requests
"""

import logging
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, Dict, Any
import asyncio
from datetime import datetime
import re

from ..services.enhanced_token_manager import get_enhanced_token_manager, TokenStatus

logger = logging.getLogger(__name__)


class TokenExpiryMiddleware(BaseHTTPMiddleware):
    """
    Middleware to detect and handle token expiry automatically
    """
    
    def __init__(self, app, auto_handle_expiry: bool = True):
        super().__init__(app)
        self.auto_handle_expiry = auto_handle_expiry
        
        # Patterns that indicate token expiry
        self.expiry_patterns = [
            r"token.*invalid",
            r"token.*expired", 
            r"session.*expired",
            r"unauthorized",
            r"authentication.*failed",
            r"access.*denied",
            r"401",
            r"403"
        ]
        
        # Compile regex patterns for performance
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.expiry_patterns]
        
        # Track expiry detection
        self.expiry_detected_at = None
        self.last_expiry_notification = None
        
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Main middleware dispatch method
        """
        # Skip non-API requests
        if not request.url.path.startswith("/api"):
            return await call_next(request)
        
        # Skip token management endpoints to avoid recursion
        if "/token" in request.url.path:
            return await call_next(request)
        
        try:
            # Process the request
            response = await call_next(request)
            
            # Check if response indicates token expiry
            if await self._is_token_expiry_response(response):
                logger.warning(f"Token expiry detected in response from {request.url.path}")
                return await self._handle_token_expiry_response(request, response)
            
            return response
            
        except Exception as e:
            # Check if exception indicates token expiry
            if self._is_token_expiry_exception(e):
                logger.warning(f"Token expiry detected in exception from {request.url.path}: {str(e)}")
                return await self._handle_token_expiry_exception(request, e)
            
            # Re-raise if not token related
            raise e
    
    async def _is_token_expiry_response(self, response: Response) -> bool:
        """
        Check if response indicates token expiry
        """
        # Check status codes
        if response.status_code in [401, 403]:
            return True
        
        # Check response body for token expiry patterns
        if hasattr(response, 'body') and response.body:
            try:
                body_text = response.body.decode('utf-8').lower()
                return any(pattern.search(body_text) for pattern in self.compiled_patterns)
            except:
                return False
        
        return False
    
    def _is_token_expiry_exception(self, exception: Exception) -> bool:
        """
        Check if exception indicates token expiry
        """
        error_text = str(exception).lower()
        return any(pattern.search(error_text) for pattern in self.compiled_patterns)
    
    async def _handle_token_expiry_response(self, request: Request, response: Response) -> JSONResponse:
        """
        Handle token expiry detected in response
        """
        if self.auto_handle_expiry:
            await self._trigger_token_expiry_handling()
        
        # Return standardized expiry response
        return JSONResponse(
            status_code=401,
            content={
                "status": "error",
                "error_type": "token_expired",
                "message": "Access token has expired",
                "details": {
                    "detected_at": datetime.now().isoformat(),
                    "endpoint": str(request.url.path),
                    "method": request.method,
                    "auto_recovery_triggered": self.auto_handle_expiry
                },
                "recovery": {
                    "login_url": await self._get_login_url(),
                    "recovery_endpoint": "/api/v3/token/recovery/instructions",
                    "status_endpoint": "/api/v3/token/status"
                }
            }
        )
    
    async def _handle_token_expiry_exception(self, request: Request, exception: Exception) -> JSONResponse:
        """
        Handle token expiry detected in exception
        """
        if self.auto_handle_expiry:
            await self._trigger_token_expiry_handling()
        
        # Return standardized expiry response
        return JSONResponse(
            status_code=401,
            content={
                "status": "error",
                "error_type": "token_expired",
                "message": f"Token expiry detected: {str(exception)[:100]}",
                "details": {
                    "detected_at": datetime.now().isoformat(),
                    "endpoint": str(request.url.path),
                    "method": request.method,
                    "original_error": str(exception)[:200],
                    "auto_recovery_triggered": self.auto_handle_expiry
                },
                "recovery": {
                    "login_url": await self._get_login_url(),
                    "recovery_endpoint": "/api/v3/token/recovery/instructions",
                    "status_endpoint": "/api/v3/token/status"
                }
            }
        )
    
    async def _trigger_token_expiry_handling(self):
        """
        Trigger automatic token expiry handling
        """
        try:
            # Avoid duplicate handling within short time window
            now = datetime.now()
            if (self.last_expiry_notification and 
                (now - self.last_expiry_notification).seconds < 60):
                return
            
            self.last_expiry_notification = now
            self.expiry_detected_at = now
            
            # Get token manager and handle expiry
            token_manager = await get_enhanced_token_manager()
            
            # Create mock validation result for expiry
            from ..services.enhanced_token_manager import TokenValidationResult
            expiry_result = TokenValidationResult(
                status=TokenStatus.EXPIRED,
                message="Token expiry detected by middleware",
                error_code="MIDDLEWARE_DETECTION"
            )
            
            # Handle expiry (this will send notifications, generate login URL, etc.)
            await token_manager.handle_token_expiry(expiry_result)
            
            logger.info("✅ Token expiry handling triggered by middleware")
            
        except Exception as e:
            logger.error(f"Failed to trigger token expiry handling: {e}")
    
    async def _get_login_url(self) -> str:
        """
        Get login URL for token refresh
        """
        try:
            from ..config.zerodha_config import ZerodhaConfig
            config = ZerodhaConfig()
            
            if config.API_KEY:
                timestamp = int(datetime.now().timestamp())
                return f"https://kite.trade/connect/login?api_key={config.API_KEY}&v=3&state={timestamp}"
            else:
                return "https://kite.trade/connect/login"
                
        except Exception as e:
            logger.error(f"Failed to generate login URL: {e}")
            return "https://kite.trade/connect/login"


class TokenValidationInterceptor:
    """
    Interceptor for proactive token validation before API calls
    """
    
    def __init__(self, validate_every_minutes: int = 30):
        self.validate_every_minutes = validate_every_minutes
        self.last_validation = None
        self.validation_in_progress = False
    
    async def intercept_request(self, request: Request) -> bool:
        """
        Intercept request and validate token if needed
        Returns True if request should proceed, False if token is invalid
        """
        # Skip non-API requests
        if not request.url.path.startswith("/api"):
            return True
        
        # Skip token management endpoints
        if "/token" in request.url.path or "/auth" in request.url.path:
            return True
        
        # Check if validation is needed
        if await self._should_validate_token():
            return await self._validate_token_before_request()
        
        return True
    
    async def _should_validate_token(self) -> bool:
        """
        Check if token validation is needed
        """
        if self.validation_in_progress:
            return False
        
        if not self.last_validation:
            return True
        
        # Check if enough time has passed
        time_since_validation = datetime.now() - self.last_validation
        return time_since_validation.total_seconds() > (self.validate_every_minutes * 60)
    
    async def _validate_token_before_request(self) -> bool:
        """
        Validate token before allowing request
        """
        try:
            self.validation_in_progress = True
            
            token_manager = await get_enhanced_token_manager()
            validation_result = await token_manager.validate_token()
            
            self.last_validation = datetime.now()
            
            if validation_result.status == TokenStatus.VALID:
                logger.debug("✅ Proactive token validation successful")
                return True
            else:
                logger.warning(f"❌ Proactive token validation failed: {validation_result.message}")
                return False
                
        except Exception as e:
            logger.error(f"Proactive token validation error: {e}")
            return True  # Allow request to proceed on validation error
        finally:
            self.validation_in_progress = False


def create_token_expiry_middleware(auto_handle: bool = True):
    """
    Factory function to create token expiry middleware
    """
    def middleware_factory(app):
        return TokenExpiryMiddleware(app, auto_handle_expiry=auto_handle)
    
    return middleware_factory


# Global interceptor instance
token_interceptor = TokenValidationInterceptor()


async def validate_token_before_request(request: Request) -> bool:
    """
    Global function to validate token before requests
    """
    return await token_interceptor.intercept_request(request)
