"""
Additional Master Signal Routes for Enhanced Frontend Integration
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime
import logging

from ..quant.master_signal_generator import MasterSignal, SignalAction, SignalStrength
from ..services.signal_storage_service import SignalStorageService

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
signal_storage = SignalStorageService()

@router.post("/master-signal/quick")
async def get_quick_signals(request: dict):
    """
    Get quick signals for multiple symbols (compact format for dashboard)
    """
    try:
        symbols = request.get('symbols', ['NIFTY', 'BANKNIFTY'])
        quick_signals = []
        
        for symbol in symbols:
            # Get latest signal for each symbol
            recent_signals = signal_storage.get_strategy_signals(
                strategy_name="master_signal_generator",
                symbol=symbol,
                limit=1
            )
            
            if recent_signals:
                signal_data = recent_signals[0]
                metadata = signal_data.get('metadata', {})
                
                # Check if signal is still valid
                expires_at_str = metadata.get('expires_at')
                is_valid = True
                if expires_at_str:
                    try:
                        expires_at = datetime.fromisoformat(expires_at_str.replace('Z', '+00:00'))
                        is_valid = datetime.now() <= expires_at
                    except:
                        pass
                
                if is_valid:
                    confidence = signal_data.get('confidence', 0)
                    strategy_agreement = metadata.get('strategy_agreement', 0)
                    total_strategies = metadata.get('total_strategies', 1)
                    
                    # Calculate traffic light based on confidence and agreement
                    traffic_light = 'RED'
                    if confidence > 0.7 and strategy_agreement > 0.7:
                        traffic_light = 'GREEN'
                    elif confidence > 0.5 or strategy_agreement > 0.5:
                        traffic_light = 'YELLOW'
                    
                    quick_signals.append({
                        'action': signal_data.get('action', 'WAIT'),
                        'symbol': symbol,
                        'confidence': confidence,
                        'position_size': signal_data.get('position_size', 0),
                        'reasoning': signal_data.get('reasoning', 'No reasoning available'),
                        'strategies_agreed': int(strategy_agreement * total_strategies),
                        'total_strategies': total_strategies,
                        'traffic_light': traffic_light,
                        'target_price': metadata.get('target_price'),
                        'stop_loss': metadata.get('stop_loss'),
                        'risk_reward_ratio': metadata.get('risk_reward_ratio'),
                        'timeframe': metadata.get('timeframe', '5m'),
                        'strength': metadata.get('strength', 'MODERATE')
                    })
        
        return {
            'signals': quick_signals,
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting quick signals: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/master-signal/history")
async def get_signal_history(
    symbol: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None
):
    """
    Get paginated signal history
    """
    try:
        # Calculate offset
        offset = (page - 1) * per_page
        
        # Get signals from storage
        all_signals = signal_storage.get_strategy_signals(
            strategy_name="master_signal_generator",
            symbol=symbol,
            limit=per_page + offset
        )
        
        # Apply pagination
        paginated_signals = all_signals[offset:offset + per_page]
        
        # Format for frontend
        formatted_signals = []
        for signal in paginated_signals:
            metadata = signal.get('metadata', {})
            
            formatted_signal = {
                'id': signal.get('id', ''),
                'symbol': signal.get('symbol', ''),
                'action': signal.get('action', 'WAIT'),
                'confidence': signal.get('confidence', 0),
                'timestamp': signal.get('created_at', ''),
                'status': 'ACTIVE',  # Default status
                'reasoning': signal.get('reasoning', ''),
                'position_size': signal.get('position_size', 0),
                'metadata': metadata
            }
            
            # Add performance data if available
            if 'performance' in metadata:
                formatted_signal['performance'] = metadata['performance']
            
            formatted_signals.append(formatted_signal)
        
        return {
            'signals': formatted_signals,
            'total': len(all_signals),
            'page': page,
            'per_page': per_page,
            'total_pages': (len(all_signals) + per_page - 1) // per_page
        }
        
    except Exception as e:
        logger.error(f"Error getting signal history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/master-signal/analytics/{signal_id}")
async def get_signal_analytics(signal_id: str):
    """
    Get detailed analytics for a specific signal
    """
    try:
        # This would integrate with a more sophisticated analytics system
        # For now, return placeholder data
        return {
            'signal_id': signal_id,
            'performance_metrics': {
                'execution_time': 2.5,
                'market_impact': 0.001,
                'slippage': 0.0005,
                'fill_rate': 0.98
            },
            'market_context': {
                'volatility': 0.15,
                'trend_strength': 0.7,
                'market_regime': 'TRENDING',
                'liquidity_score': 0.85
            },
            'risk_metrics': {
                'value_at_risk': 0.02,
                'max_loss': 0.05,
                'risk_reward_ratio': 2.5,
                'correlation_impact': 0.1
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting signal analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/master-signal/execute/{signal_id}")
async def execute_signal(signal_id: str, request: dict):
    """
    Execute/track a signal
    """
    try:
        quantity = request.get('quantity')
        
        # This would integrate with the actual trading system
        # For now, return success with placeholder data
        return {
            'signal_id': signal_id,
            'execution_status': 'PENDING',
            'order_id': f"ORD_{signal_id[:8]}",
            'quantity': quantity,
            'execution_time': datetime.now().isoformat(),
            'message': 'Signal execution initiated'
        }
        
    except Exception as e:
        logger.error(f"Error executing signal: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
