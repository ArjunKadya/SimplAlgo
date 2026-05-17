"""
Zerodha API Integration Endpoints
"""
from fastapi import APIRouter, HTTPException, Request, BackgroundTasks
from fastapi.responses import RedirectResponse
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from backend.api.zerodha_client import ZerodhaAPIClient, create_zerodha_client
from backend.config.zerodha_config import zerodha_config

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/zerodha", tags=["zerodha"])

# Store active sessions (in production, use Redis or database)
active_sessions = {}

@router.get("/login")
async def initiate_login():
    """
    Initiate Zerodha login process
    """
    try:
        login_url = zerodha_config.get_login_url()
        
        if not zerodha_config.API_KEY:
            raise HTTPException(
                status_code=400, 
                detail="API_KEY not configured. Please set ZERODHA_API_KEY environment variable."
            )
        
        return {
            "login_url": login_url,
            "message": "Redirect user to this URL for authentication"
        }
        
    except Exception as e:
        logger.error(f"Error initiating login: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/callback")
async def handle_callback(request_token: Optional[str] = None, action: Optional[str] = None, status: Optional[str] = None):
    """
    Handle OAuth callback from Zerodha
    This is where users are redirected after authorizing your app
    """
    try:
        if status == "success" and request_token:
            # Create API client and generate session
            client = create_zerodha_client()
            session_data = client.generate_session(request_token)
            
            if session_data:
                # Store session data (in production, use secure storage)
                user_id = session_data['data']['user_id']
                active_sessions[user_id] = {
                    'access_token': session_data['data']['access_token'],
                    'refresh_token': session_data['data']['refresh_token'],
                    'user_id': user_id,
                    'login_time': datetime.now(),
                    'api_key': zerodha_config.API_KEY
                }
                
                logger.info(f"User {user_id} authenticated successfully")
                
                # Redirect to frontend dashboard
                return RedirectResponse(
                    url="http://localhost:3000/dashboard?auth=success",
                    status_code=302
                )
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

@router.post("/postback")
async def handle_postback(request: Request, background_tasks: BackgroundTasks):
    """
    Handle postback webhooks from Zerodha
    This receives real-time updates about orders, positions, etc.
    """
    try:
        # Get the raw request body
        body = await request.body()
        
        # Parse form data (Zerodha sends form-encoded data)
        form_data = await request.form()
        postback_data = dict(form_data)
        
        logger.info(f"Received postback: {postback_data}")
        
        # Process postback in background
        background_tasks.add_task(process_postback, postback_data)
        
        return {"status": "received"}
        
    except Exception as e:
        logger.error(f"Error handling postback: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def process_postback(data: Dict[str, Any]):
    """
    Process postback data in background
    """
    try:
        order_id = data.get('order_id')
        status = data.get('status')
        user_id = data.get('user_id')
        
        logger.info(f"Processing postback for order {order_id}, status: {status}, user: {user_id}")
        
        # Update order status in your database
        # Trigger any necessary actions based on order status
        # Send notifications to frontend via WebSocket
        
        # Example actions based on order status
        if status == "COMPLETE":
            logger.info(f"Order {order_id} completed successfully")
            # Update position tracking
            # Trigger next strategy actions
            
        elif status == "REJECTED":
            logger.warning(f"Order {order_id} rejected")
            # Handle rejection logic
            # Maybe retry or adjust strategy
            
        elif status == "CANCELLED":
            logger.info(f"Order {order_id} cancelled")
            # Update strategy state
            
    except Exception as e:
        logger.error(f"Error processing postback: {e}")

@router.get("/status")
async def get_connection_status():
    """
    Check Zerodha API connection status
    """
    try:
        config_status = zerodha_config.validate_config()
        
        return {
            "config_valid": config_status["valid"],
            "errors": config_status["errors"],
            "warnings": config_status["warnings"],
            "active_sessions": len(active_sessions),
            "api_key_configured": bool(zerodha_config.API_KEY)
        }
        
    except Exception as e:
        logger.error(f"Error checking status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profile")
async def get_user_profile(user_id: Optional[str] = None):
    """
    Get user profile information
    """
    try:
        if not user_id:
            # Get first active session if no user_id provided
            if not active_sessions:
                raise HTTPException(status_code=401, detail="No active sessions")
            user_id = list(active_sessions.keys())[0]
        
        if user_id not in active_sessions:
            raise HTTPException(status_code=401, detail="Invalid session")
        
        session = active_sessions[user_id]
        client = create_zerodha_client(
            api_key=session['api_key'],
            access_token=session['access_token']
        )
        
        profile = client.get_profile()
        if profile:
            return profile
        else:
            raise HTTPException(status_code=400, detail="Failed to get profile")
            
    except Exception as e:
        logger.error(f"Error getting profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions")
async def get_positions(user_id: Optional[str] = None):
    """
    Get current positions
    """
    try:
        if not user_id:
            if not active_sessions:
                raise HTTPException(status_code=401, detail="No active sessions")
            user_id = list(active_sessions.keys())[0]
        
        if user_id not in active_sessions:
            raise HTTPException(status_code=401, detail="Invalid session")
        
        session = active_sessions[user_id]
        client = create_zerodha_client(
            api_key=session['api_key'],
            access_token=session['access_token']
        )
        
        positions = client.get_positions()
        return {"positions": positions}
        
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/margins")
async def get_margins(user_id: Optional[str] = None):
    """
    Get margin information
    """
    try:
        if not user_id:
            if not active_sessions:
                raise HTTPException(status_code=401, detail="No active sessions")
            user_id = list(active_sessions.keys())[0]
        
        if user_id not in active_sessions:
            raise HTTPException(status_code=401, detail="Invalid session")
        
        session = active_sessions[user_id]
        client = create_zerodha_client(
            api_key=session['api_key'],
            access_token=session['access_token']
        )
        
        margins = client.get_margins()
        return margins
        
    except Exception as e:
        logger.error(f"Error getting margins: {e}")
        raise HTTPException(status_code=500, detail=str(e))
