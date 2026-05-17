"""
Enhanced Authentication Service - Aligned with Official PyKiteConnect Examples
Based on official flask_app.py example patterns
"""

import logging
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
from kiteconnect import KiteConnect
import secrets

from ..config.zerodha_config import zerodha_config

logger = logging.getLogger(__name__)

class EnhancedAuthService:
    """Enhanced authentication service following official PyKiteConnect patterns"""
    
    def __init__(self):
        self.api_key = zerodha_config.API_KEY
        self.api_secret = zerodha_config.API_SECRET
        self.sessions: Dict[str, Dict[str, Any]] = {}
        
    def get_login_url(self) -> str:
        """Generate login URL - following official pattern"""
        if not self.api_key:
            raise ValueError("API key not configured")
            
        kite = KiteConnect(api_key=self.api_key)
        return kite.login_url()
    
    def generate_session(self, request_token: str) -> Dict[str, Any]:
        """
        Generate session from request token - following official pattern
        Based on simple.py and flask_app.py examples
        """
        try:
            if not self.api_key or not self.api_secret:
                raise ValueError("API credentials not configured")
                
            kite = KiteConnect(api_key=self.api_key)
            
            # Generate session - this follows the exact pattern from official examples
            session_response = kite.generate_session(request_token, api_secret=self.api_secret)
            
            # Handle response properly - it should be a dict
            if isinstance(session_response, dict):
                session_data = session_response
            else:
                # If it's not a dict, try to parse it
                logger.warning(f"Unexpected session response type: {type(session_response)}")
                session_data = {"user_id": "unknown", "access_token": str(session_response)}
            
            # Store session with proper structure
            session_id = secrets.token_urlsafe(32)
            self.sessions[session_id] = {
                "user_id": session_data.get("user_id", "unknown"),
                "access_token": session_data.get("access_token", ""),
                "refresh_token": session_data.get("refresh_token"),
                "public_token": session_data.get("public_token"),
                "created_at": datetime.now(),
                "expires_at": datetime.now() + timedelta(days=1),  # Sessions expire after 1 day
                "kite_instance": None  # Will be created when needed
            }
            
            logger.info(f"Session created for user: {session_data.get('user_id', 'unknown')}")
            
            return {
                "session_id": session_id,
                "user_id": session_data.get("user_id", "unknown"),
                "access_token": session_data.get("access_token", ""),
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Error generating session: {e}")
            raise ValueError(f"Authentication failed: {str(e)}")
    
    def get_kite_instance(self, session_id: str) -> KiteConnect:
        """Get authenticated KiteConnect instance for a session"""
        if session_id not in self.sessions:
            raise ValueError("Invalid session")
            
        session = self.sessions[session_id]
        
        # Check if session is expired
        if datetime.now() > session["expires_at"]:
            del self.sessions[session_id]
            raise ValueError("Session expired")
        
        # Create or return existing KiteConnect instance
        if not session["kite_instance"]:
            kite = KiteConnect(api_key=self.api_key)
            kite.set_access_token(session["access_token"])
            session["kite_instance"] = kite
            
        return session["kite_instance"]
    
    def validate_session(self, session_id: str) -> bool:
        """Validate if session is active and not expired"""
        if session_id not in self.sessions:
            return False
            
        session = self.sessions[session_id]
        if datetime.now() > session["expires_at"]:
            del self.sessions[session_id]
            return False
            
        return True
    
    def get_user_profile(self, session_id: str) -> Dict[str, Any]:
        """Get user profile - following official pattern"""
        try:
            kite = self.get_kite_instance(session_id)
            profile_response = kite.profile()
            
            # Handle response properly - it should be a dict
            if isinstance(profile_response, dict):
                profile = profile_response
            else:
                logger.warning(f"Unexpected profile response type: {type(profile_response)}")
                profile = {}
            
            return {
                "user_id": profile.get("user_id", "unknown"),
                "user_name": profile.get("user_name", ""),
                "email": profile.get("email", ""),
                "broker": profile.get("broker", ""),
                "exchanges": profile.get("exchanges", []),
                "products": profile.get("products", []),
                "order_types": profile.get("order_types", []),
                "avatar_url": profile.get("avatar_url"),
                "user_type": profile.get("user_type"),
                "poa": profile.get("poa", False)
            }
            
        except Exception as e:
            logger.error(f"Error fetching profile: {e}")
            raise
    
    def logout_session(self, session_id: str) -> bool:
        """Logout and invalidate session"""
        try:
            if session_id in self.sessions:
                # Get the KiteConnect instance to properly logout
                session = self.sessions[session_id]
                if session.get("kite_instance"):
                    try:
                        # Invalidate the access token on Zerodha's end
                        kite = session["kite_instance"]
                        kite.invalidate_access_token()
                    except Exception as e:
                        logger.warning(f"Error invalidating token on Zerodha: {e}")
                
                # Remove session from our storage
                del self.sessions[session_id]
                logger.info("Session logged out successfully")
                return True
            return False
        except Exception as e:
            logger.error(f"Error during logout: {e}")
            return False
    
    def cleanup_expired_sessions(self):
        """Cleanup expired sessions - should be called periodically"""
        current_time = datetime.now()
        expired_sessions = [
            session_id for session_id, session in self.sessions.items()
            if current_time > session["expires_at"]
        ]
        
        for session_id in expired_sessions:
            del self.sessions[session_id]
            
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
    
    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session information"""
        if session_id not in self.sessions:
            return None
            
        session = self.sessions[session_id]
        return {
            "user_id": session["user_id"],
            "created_at": session["created_at"].isoformat(),
            "expires_at": session["expires_at"].isoformat(),
            "is_valid": datetime.now() < session["expires_at"]
        }

# Global instance
enhanced_auth = EnhancedAuthService()
