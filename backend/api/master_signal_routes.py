"""
Master Signal API Routes for Cognitive Load Reduction
Provides simplified, actionable trading signals with traffic light system
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, Optional
import pandas as pd
import logging
from datetime import datetime

from ..quant.comprehensive_strategy_engine import ComprehensiveStrategyEngine
from ..quant.master_signal_generator import MasterSignal, SignalAction, SignalStrength
from ..services.signal_storage_service import SignalStorageService

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
signal_storage = SignalStorageService()
strategy_engine = ComprehensiveStrategyEngine(signal_storage)

@router.post("/master-signal/generate")
async def generate_master_signal(
    market_data: Dict[str, Any],
    account_balance: float = 1000000,
    background_tasks: BackgroundTasks = None
):
    """
    Generate single master signal for cognitive load reduction
    Returns clear BUY/SELL/WAIT decision with traffic light system
    """
    try:
        # Convert market data to DataFrames
        processed_data = {}
        for key, data in market_data.items():
            if isinstance(data, list) and data:
                processed_data[key] = pd.DataFrame(data)
            elif isinstance(data, dict):
                processed_data[key] = pd.DataFrame([data])
        
        # Generate master signal
        master_signal = await strategy_engine.generate_master_signal(
            processed_data, account_balance
        )
        
        if not master_signal:
            return {
                "status": "NO_SIGNAL",
                "message": "No clear signal available at this time",
                "action": "WAIT",
                "confidence": 0,
                "timestamp": datetime.now().isoformat()
            }
        
        # Note: Signal storage is handled automatically by the ComprehensiveStrategyEngine
        # No need to store again here to avoid duplicates
        
        # Get simplified summary for UI
        signal_summary = strategy_engine.get_simplified_signal_summary(master_signal)
        
        return {
            "status": "SUCCESS",
            "signal": signal_summary,
            "raw_signal": {
                "action": master_signal.action.value,
                "confidence": master_signal.confidence,
                "strength": master_signal.strength.value,
                "symbol": master_signal.symbol,
                "position_size": master_signal.position_size,
                "target_price": master_signal.target_price,
                "stop_loss": master_signal.stop_loss,
                "reasoning": master_signal.reasoning,
                "timeframe": master_signal.timeframe,
                "market_context": master_signal.market_context,
                "risk_reward_ratio": master_signal.risk_reward_ratio,
                "strategy_agreement": master_signal.strategy_agreement,
                "expires_at": master_signal.expires_at.isoformat()
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error generating master signal: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/master-signal/current")
async def get_current_master_signal(symbol: str = "NIFTY"):
    """Get the most recent master signal for a symbol"""
    try:
        # Get recent master signals from storage
        recent_signals = signal_storage.get_strategy_signals(
            strategy_name="master_signal_generator",
            symbol=symbol,
            limit=1
        )
        
        if not recent_signals:
            return {
                "status": "NO_SIGNAL",
                "message": "No recent master signals found",
                "action": "WAIT"
            }
        
        latest_signal = recent_signals[0]
        metadata = latest_signal.get('metadata', {})
        
        # Check if signal is still valid (not expired)
        expires_at_str = metadata.get('expires_at')
        if expires_at_str:
            try:
                expires_at = datetime.fromisoformat(expires_at_str.replace('Z', '+00:00'))
                if datetime.now() > expires_at:
                    return {
                        "status": "EXPIRED",
                        "message": "Latest signal has expired",
                        "action": "WAIT"
                    }
            except:
                pass  # If parsing fails, continue with the signal
        
        # Format response
        return {
            "status": "ACTIVE_SIGNAL",
            "signal": {
                "action": metadata.get('action', 'WAIT'),
                "action_emoji": _get_action_emoji(metadata.get('action', 'WAIT')),
                "confidence": int(latest_signal.get('confidence', 0) * 100),
                "strength": metadata.get('strength', 'RED'),
                "color": _get_strength_color(metadata.get('strength', 'RED')),
                "symbol": latest_signal.get('symbol', symbol),
                "position_size": f"₹{metadata.get('position_size', 0):,.0f}",
                "target_price": f"₹{metadata.get('target_price', 0):.2f}",
                "stop_loss": f"₹{metadata.get('stop_loss', 0):.2f}",
                "risk_reward": f"{metadata.get('risk_reward_ratio', 1.0):.1f}:1",
                "reasoning": metadata.get('reasoning', 'No reasoning available'),
                "timeframe": metadata.get('timeframe', 'Unknown'),
                "market_context": metadata.get('market_context', 'normal').replace('_', ' ').title()
            },
            "timestamp": latest_signal.get('timestamp', datetime.now().isoformat())
        }
        
    except Exception as e:
        logger.error(f"Error getting current master signal: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/master-signal/traffic-light")
async def get_traffic_light_status():
    """Get simplified traffic light status for all symbols"""
    try:
        symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY"]
        traffic_light_status = {}
        
        for symbol in symbols:
            recent_signals = signal_storage.get_strategy_signals(
                strategy_name="master_signal_generator",
                symbol=symbol,
                limit=1
            )
            
            if recent_signals:
                latest_signal = recent_signals[0]
                metadata = latest_signal.get('metadata', {})
                
                # Check expiry
                is_expired = False
                expires_at_str = metadata.get('expires_at')
                if expires_at_str:
                    try:
                        expires_at = datetime.fromisoformat(expires_at_str.replace('Z', '+00:00'))
                        is_expired = datetime.now() > expires_at
                    except:
                        pass
                
                if is_expired:
                    traffic_light_status[symbol] = {
                        "status": "RED",
                        "action": "WAIT",
                        "message": "Signal expired"
                    }
                else:
                    strength = metadata.get('strength', 'RED')
                    action = metadata.get('action', 'WAIT')
                    confidence = int(latest_signal.get('confidence', 0) * 100)
                    
                    traffic_light_status[symbol] = {
                        "status": strength,
                        "action": action,
                        "confidence": confidence,
                        "color": _get_strength_color(strength),
                        "emoji": _get_action_emoji(action),
                        "message": f"{action} - {confidence}% confidence"
                    }
            else:
                traffic_light_status[symbol] = {
                    "status": "RED",
                    "action": "WAIT",
                    "message": "No signals available"
                }
        
        return {
            "status": "SUCCESS",
            "traffic_light": traffic_light_status,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting traffic light status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/master-signal/dashboard")
async def get_master_signal_dashboard():
    """Get comprehensive dashboard data for master signals"""
    try:
        symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY"]
        dashboard_data = {
            "signals": {},
            "summary": {
                "total_signals": 0,
                "active_signals": 0,
                "high_confidence_signals": 0,
                "buy_signals": 0,
                "sell_signals": 0
            },
            "performance": {},
            "market_context": "normal"
        }
        
        for symbol in symbols:
            recent_signals = signal_storage.get_strategy_signals(
                strategy_name="master_signal_generator",
                symbol=symbol,
                limit=5
            )
            
            if recent_signals:
                latest_signal = recent_signals[0]
                metadata = latest_signal.get('metadata', {})
                
                # Check if signal is active
                is_active = True
                expires_at_str = metadata.get('expires_at')
                if expires_at_str:
                    try:
                        expires_at = datetime.fromisoformat(expires_at_str.replace('Z', '+00:00'))
                        is_active = datetime.now() <= expires_at
                    except:
                        pass
                
                confidence = int(latest_signal.get('confidence', 0) * 100)
                action = metadata.get('action', 'WAIT')
                
                dashboard_data["signals"][symbol] = {
                    "action": action,
                    "confidence": confidence,
                    "strength": metadata.get('strength', 'RED'),
                    "is_active": is_active,
                    "reasoning": metadata.get('reasoning', ''),
                    "market_context": metadata.get('market_context', 'normal'),
                    "timeframe": metadata.get('timeframe', ''),
                    "position_size": metadata.get('position_size', 0),
                    "risk_reward": metadata.get('risk_reward_ratio', 1.0)
                }
                
                # Update summary
                dashboard_data["summary"]["total_signals"] += 1
                if is_active:
                    dashboard_data["summary"]["active_signals"] += 1
                if confidence >= 85:
                    dashboard_data["summary"]["high_confidence_signals"] += 1
                if action in ["BUY", "STRONG_BUY"]:
                    dashboard_data["summary"]["buy_signals"] += 1
                elif action in ["SELL", "STRONG_SELL"]:
                    dashboard_data["summary"]["sell_signals"] += 1
        
        # Determine overall market context
        contexts = [signal.get("market_context", "normal") for signal in dashboard_data["signals"].values()]
        if contexts:
            dashboard_data["market_context"] = max(set(contexts), key=contexts.count)
        
        return {
            "status": "SUCCESS",
            "dashboard": dashboard_data,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting master signal dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/master-signal/feedback")
async def submit_signal_feedback(
    signal_id: str,
    outcome: str,  # "SUCCESS", "FAILURE", "PARTIAL"
    pnl: float = 0.0,
    comments: Optional[str] = None
):
    """Submit feedback on master signal performance for continuous improvement"""
    try:
        # Store feedback for signal performance tracking
        feedback_data = {
            "signal_id": signal_id,
            "outcome": outcome,
            "pnl": pnl,
            "comments": comments,
            "timestamp": datetime.now().isoformat()
        }
        
        # This would typically be stored in a feedback table for ML model improvement
        logger.info(f"Signal feedback received: {feedback_data}")
        
        return {
            "status": "SUCCESS",
            "message": "Feedback recorded successfully",
            "feedback_id": f"fb_{signal_id}_{int(datetime.now().timestamp())}"
        }
        
    except Exception as e:
        logger.error(f"Error submitting signal feedback: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Helper functions
def _get_action_emoji(action: str) -> str:
    """Get emoji for action"""
    emoji_map = {
        "BUY": "📈",
        "SELL": "📉",
        "STRONG_BUY": "🚀",
        "STRONG_SELL": "⬇️",
        "WAIT": "⏳"
    }
    return emoji_map.get(action, "⏳")

def _get_strength_color(strength: str) -> str:
    """Get color for signal strength"""
    color_map = {
        "GREEN": "#22c55e",    # High confidence
        "YELLOW": "#eab308",   # Medium confidence  
        "RED": "#ef4444"       # Low confidence
    }
    return color_map.get(strength, "#6b7280")
