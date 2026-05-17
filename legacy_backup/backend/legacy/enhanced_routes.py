"""
Enhanced API Routes - Updated with Official PyKiteConnect Patterns
Based on validation against official examples
"""

from fastapi import APIRouter, HTTPException, Request, Depends, BackgroundTasks
from fastapi.responses import RedirectResponse
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from pydantic import BaseModel

from backend.services.enhanced_auth import enhanced_auth
from backend.services.enhanced_streaming import EnhancedStreamingService
from backend.services.enhanced_gtt import EnhancedGTTService
from backend.config.zerodha_config import zerodha_config

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v2", tags=["enhanced-api"])

# Pydantic models for request validation
class GTTOrderRequest(BaseModel):
    tradingsymbol: str
    exchange: str
    trigger_price: float
    last_price: float
    transaction_type: str
    quantity: int
    order_type: str = "LIMIT"
    product: str = "CNC"
    price: Optional[float] = None

class OCOGTTRequest(BaseModel):
    tradingsymbol: str
    exchange: str
    trigger_price_1: float
    trigger_price_2: float
    last_price: float
    transaction_type: str
    quantity: int
    order_type: str = "LIMIT"
    product: str = "CNC"

class ModifyGTTRequest(BaseModel):
    trigger_price: float
    last_price: float
    quantity: Optional[int] = None

# Global services
streaming_services: Dict[str, EnhancedStreamingService] = {}
gtt_services: Dict[str, EnhancedGTTService] = {}

def get_session_id(request: Request) -> str:
    """Extract session ID from request headers or cookies"""
    session_id = request.headers.get("X-Session-ID")
    if not session_id:
        session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="Session ID required")
    return session_id

def validate_session(session_id: str) -> bool:
    """Validate session"""
    if not enhanced_auth.validate_session(session_id):
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return True

# Authentication endpoints
@router.get("/auth/login")
async def initiate_login():
    """Initiate Zerodha login - enhanced version following official patterns"""
    try:
        login_url = enhanced_auth.get_login_url()
        
        return {
            "success": True,
            "login_url": login_url,
            "message": "Redirect user to this URL for authentication",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error initiating login: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/auth/callback")
async def handle_callback(
    request_token: Optional[str] = None,
    action: Optional[str] = None,
    status: Optional[str] = None
):
    """Handle OAuth callback - enhanced version following official patterns"""
    try:
        if status == "success" and request_token:
            session_data = enhanced_auth.generate_session(request_token)
            
            if session_data["success"]:
                logger.info(f"User {session_data['user_id']} authenticated successfully")
                
                # Redirect to frontend with session info
                redirect_url = f"http://localhost:3000/dashboard?auth=success&session_id={session_data['session_id']}"
                return RedirectResponse(url=redirect_url, status_code=302)
            else:
                raise HTTPException(status_code=400, detail="Failed to generate session")
                
        else:
            logger.error(f"Authentication failed: {status}")
            return RedirectResponse(
                url="http://localhost:3000/dashboard?auth=failed",
                status_code=302
            )
            
    except Exception as e:
        logger.error(f"Error handling callback: {e}")
        return RedirectResponse(
            url="http://localhost:3000/dashboard?auth=error",
            status_code=302
        )

@router.get("/auth/profile")
async def get_profile(session_id: str = Depends(get_session_id)):
    """Get user profile - enhanced version"""
    try:
        validate_session(session_id)
        profile = enhanced_auth.get_user_profile(session_id)
        
        return {
            "success": True,
            "profile": profile,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/auth/logout")
async def logout(session_id: str = Depends(get_session_id)):
    """Logout user - enhanced version"""
    try:
        success = enhanced_auth.logout_session(session_id)
        
        # Clean up services for this session
        if session_id in streaming_services:
            streaming_services[session_id].stop_streaming()
            del streaming_services[session_id]
        
        if session_id in gtt_services:
            del gtt_services[session_id]
        
        return {
            "success": success,
            "message": "Logged out successfully" if success else "Session not found",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error during logout: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Streaming endpoints
@router.post("/streaming/start")
async def start_streaming(session_id: str = Depends(get_session_id)):
    """Start real-time streaming - enhanced version following ticker.py patterns"""
    try:
        validate_session(session_id)
        
        # Get KiteConnect instance for this session
        kite = enhanced_auth.get_kite_instance(session_id)
        
        # Create streaming service if not exists
        if session_id not in streaming_services:
            access_token = getattr(kite, 'access_token', '') or ''
            streaming_services[session_id] = EnhancedStreamingService(
                api_key=zerodha_config.API_KEY,
                access_token=access_token
            )
        
        streaming_service = streaming_services[session_id]
        streaming_service.start_streaming()
        
        return {
            "success": True,
            "message": "Streaming started successfully",
            "connection_status": streaming_service.get_connection_status(),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error starting streaming: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/streaming/stop")
async def stop_streaming(session_id: str = Depends(get_session_id)):
    """Stop real-time streaming"""
    try:
        validate_session(session_id)
        
        if session_id in streaming_services:
            streaming_services[session_id].stop_streaming()
            del streaming_services[session_id]
            
            return {
                "success": True,
                "message": "Streaming stopped successfully",
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "message": "No active streaming session found",
                "timestamp": datetime.now().isoformat()
            }
        
    except Exception as e:
        logger.error(f"Error stopping streaming: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/streaming/status")
async def get_streaming_status(session_id: str = Depends(get_session_id)):
    """Get streaming status"""
    try:
        validate_session(session_id)
        
        if session_id in streaming_services:
            status = streaming_services[session_id].get_connection_status()
            health = streaming_services[session_id].health_check()
            
            return {
                "success": True,
                "status": status,
                "health": health,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "message": "No active streaming session",
                "status": {"is_connected": False},
                "timestamp": datetime.now().isoformat()
            }
        
    except Exception as e:
        logger.error(f"Error getting streaming status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/streaming/data")
async def get_live_data(
    instrument_token: Optional[str] = None,
    session_id: str = Depends(get_session_id)
):
    """Get live streaming data"""
    try:
        validate_session(session_id)
        
        if session_id in streaming_services:
            data = streaming_services[session_id].get_live_data(instrument_token)
            
            return {
                "success": True,
                "data": data,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "message": "No active streaming session",
                "data": {},
                "timestamp": datetime.now().isoformat()
            }
        
    except Exception as e:
        logger.error(f"Error getting live data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# GTT endpoints following official patterns
@router.post("/gtt/single")
async def place_single_gtt(
    gtt_request: GTTOrderRequest,
    session_id: str = Depends(get_session_id)
):
    """Place single-leg GTT order - following official gtt_order.py pattern"""
    try:
        validate_session(session_id)
        
        # Get or create GTT service
        if session_id not in gtt_services:
            kite = enhanced_auth.get_kite_instance(session_id)
            gtt_services[session_id] = EnhancedGTTService(kite)
        
        gtt_service = gtt_services[session_id]
        
        result = gtt_service.place_single_leg_gtt(
            tradingsymbol=gtt_request.tradingsymbol,
            exchange=gtt_request.exchange,
            trigger_price=gtt_request.trigger_price,
            last_price=gtt_request.last_price,
            transaction_type=gtt_request.transaction_type,
            quantity=gtt_request.quantity,
            order_type=gtt_request.order_type,
            product=gtt_request.product,
            price=gtt_request.price
        )
        
        return {
            **result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error placing single GTT: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/gtt/oco")
async def place_oco_gtt(
    oco_request: OCOGTTRequest,
    session_id: str = Depends(get_session_id)
):
    """Place OCO GTT order - following official gtt_order.py pattern"""
    try:
        validate_session(session_id)
        
        # Get or create GTT service
        if session_id not in gtt_services:
            try:
                kite = enhanced_auth.get_kite_instance(session_id)
                gtt_services[session_id] = EnhancedGTTService(kite)
            except:
                gtt_services[session_id] = EnhancedGTTService()
        
        gtt_service = gtt_services[session_id]
        
        result = gtt_service.place_oco_gtt(
            tradingsymbol=oco_request.tradingsymbol,
            exchange=oco_request.exchange,
            trigger_price_1=oco_request.trigger_price_1,
            trigger_price_2=oco_request.trigger_price_2,
            last_price=oco_request.last_price,
            transaction_type=oco_request.transaction_type,
            quantity=oco_request.quantity,
            order_type=oco_request.order_type,
            product=oco_request.product
        )
        
        return {
            **result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error placing OCO GTT: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/gtt/orders")
async def get_gtt_orders(session_id: str = Depends(get_session_id)):
    """Get all GTT orders"""
    try:
        validate_session(session_id)
        
        if session_id not in gtt_services:
            try:
                kite = enhanced_auth.get_kite_instance(session_id)
                gtt_services[session_id] = EnhancedGTTService(kite)
            except:
                gtt_services[session_id] = EnhancedGTTService()
        
        gtt_service = gtt_services[session_id]
        result = gtt_service.get_gtt_orders()
        
        return {
            **result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching GTT orders: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/gtt/orders/{trigger_id}")
async def get_gtt_order(trigger_id: str, session_id: str = Depends(get_session_id)):
    """Get specific GTT order"""
    try:
        validate_session(session_id)
        
        if session_id not in gtt_services:
            try:
                kite = enhanced_auth.get_kite_instance(session_id)
                gtt_services[session_id] = EnhancedGTTService(kite)
            except:
                gtt_services[session_id] = EnhancedGTTService()
        
        gtt_service = gtt_services[session_id]
        result = gtt_service.get_gtt_order(trigger_id)
        
        return {
            **result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching GTT order: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/gtt/orders/{trigger_id}")
async def modify_gtt_order(
    trigger_id: str,
    modify_request: ModifyGTTRequest,
    session_id: str = Depends(get_session_id)
):
    """Modify GTT order"""
    try:
        validate_session(session_id)
        
        if session_id not in gtt_services:
            try:
                kite = enhanced_auth.get_kite_instance(session_id)
                gtt_services[session_id] = EnhancedGTTService(kite)
            except:
                gtt_services[session_id] = EnhancedGTTService()
        
        gtt_service = gtt_services[session_id]
        
        result = gtt_service.modify_gtt_order(
            trigger_id=trigger_id,
            trigger_price=modify_request.trigger_price,
            last_price=modify_request.last_price,
            quantity=modify_request.quantity
        )
        
        return {
            **result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error modifying GTT order: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/gtt/orders/{trigger_id}")
async def cancel_gtt_order(trigger_id: str, session_id: str = Depends(get_session_id)):
    """Cancel GTT order"""
    try:
        validate_session(session_id)
        
        if session_id not in gtt_services:
            try:
                kite = enhanced_auth.get_kite_instance(session_id)
                gtt_services[session_id] = EnhancedGTTService(kite)
            except:
                gtt_services[session_id] = EnhancedGTTService()
        
        gtt_service = gtt_services[session_id]
        result = gtt_service.cancel_gtt_order(trigger_id)
        
        return {
            **result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error canceling GTT order: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Health check endpoint
@router.get("/health")
async def health_check():
    """API health check"""
    return {
        "status": "healthy",
        "message": "Enhanced API following official PyKiteConnect patterns",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0",
        "features": [
            "Enhanced Authentication (following flask_app.py)",
            "WebSocket Streaming (following ticker.py)",
            "GTT Orders (following gtt_order.py)",
            "Session Management",
            "Mock Data Fallback"
        ]
    }
