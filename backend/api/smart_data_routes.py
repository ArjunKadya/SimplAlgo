"""
Smart Data API Routes
Provides intelligent data endpoints with automatic fallback strategy
"""

from fastapi import APIRouter, HTTPException, Query
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging

from backend.services.smart_data_service import get_smart_data_service, DataSource

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v3/smart", tags=["Smart Data"])

@router.get("/data/{instrument_token}")
async def get_smart_data(
    instrument_token: int,
    interval: str = Query(default="day", description="Data interval"),
    days: int = Query(default=30, description="Number of days of data"),
    force_live: bool = Query(default=False, description="Force live API fetch"),
    include_quality: bool = Query(default=True, description="Include data quality metrics")
):
    """
    Get intelligent data with automatic fallback strategy
    
    Fallback order:
    1. Live API (during market hours)
    2. Historical cache (recent data)
    3. Generated historical (development)
    4. Sample data (last resort)
    """
    try:
        smart_service = get_smart_data_service()
        
        # Calculate date range
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        # Get smart data with quality metrics
        result = await smart_service.get_smart_historical_data(
            instrument_token=instrument_token,
            symbol=f"TOKEN_{instrument_token}",  # Use token as symbol for now
            interval=interval,
            days=days,
            force_live=force_live
        )
        
        data, quality = result
        
        response = {
            "status": "success",
            "data": data,
            "endpoint_identifier": "SMART_DATA_ROUTE_V3",  # Debug identifier
            "metadata": {
                "instrument_token": instrument_token,
                "interval": interval,
                "days": days,
                "records": len(data),
                "from_date": from_date.isoformat(),
                "to_date": to_date.isoformat()
            }
        }
        
        if include_quality:
            response["quality"] = {
                "source": quality.source.value,
                "freshness": round(quality.freshness, 3),
                "completeness": round(quality.completeness, 3),
                "accuracy": round(quality.accuracy, 3),
                "timestamp": quality.timestamp.isoformat()
            }
        
        return response
        
    except Exception as e:
        logger.error(f"Error getting smart data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chart-data/{instrument_token}")
async def get_chart_data(
    instrument_token: int,
    interval: str = Query(default="day", description="Chart interval"),
    period: str = Query(default="1M", description="Period: 1D, 1W, 1M, 3M, 6M, 1Y")
):
    """
    Get optimized chart data with smart fallback
    Specifically formatted for chart components
    """
    try:
        # Convert period to days
        period_map = {
            "1D": 1,
            "1W": 7,
            "1M": 30,
            "3M": 90,
            "6M": 180,
            "1Y": 365
        }
        
        days = period_map.get(period, 30)
        smart_service = get_smart_data_service()
        
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        # Get data optimized for charts
        result = await smart_service.get_smart_historical_data(
            instrument_token=instrument_token,
            symbol=f"TOKEN_{instrument_token}",
            interval=interval,
            days=days
        )
        
        data, quality = result
        
        # Transform to chart format
        chart_data = []
        for candle in data:
            chart_data.append({
                "time": candle["timestamp"],
                "open": float(candle["open"]),
                "high": float(candle["high"]),
                "low": float(candle["low"]),
                "close": float(candle["close"]),
                "volume": int(candle["volume"])
            })
        
        return {
            "status": "success",
            "data": chart_data,
            "metadata": {
                "instrument_token": instrument_token,
                "interval": interval,
                "period": period,
                "data_source": quality.source.value,
                "quality_score": round((quality.freshness + quality.completeness + quality.accuracy) / 3, 3)
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting chart data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/microstructure-data/{instrument_token}")
async def get_smart_microstructure_data(
    instrument_token: int,
    hours: int = Query(default=6, description="Hours of intraday data")
):
    """
    Get microstructure data with smart fallback
    High-frequency data for order flow analysis
    """
    try:
        smart_service = get_smart_data_service()
        
        to_date = datetime.now()
        from_date = to_date - timedelta(hours=hours)
        
        # Get high-frequency data
        result = await smart_service.get_smart_historical_data(
            instrument_token=instrument_token,
            symbol=f"TOKEN_{instrument_token}",
            interval="5minute",
            days=1  # Convert hours to days
        )
        
        data, quality = result
        
        # Enhanced microstructure format
        microstructure_data = []
        for i, candle in enumerate(data):
            if i > 0:
                prev_candle = data[i-1]
                
                # Calculate microstructure metrics
                price_change = candle["close"] - prev_candle["close"]
                typical_price = (candle["high"] + candle["low"] + candle["close"]) / 3
                spread = candle["high"] - candle["low"]
                
                microstructure_data.append({
                    "timestamp": candle["timestamp"],
                    "price": candle["close"],
                    "volume": candle["volume"],
                    "high": candle["high"],
                    "low": candle["low"],
                    "vwap": typical_price,
                    "price_change": price_change,
                    "spread": spread,
                    "spread_bps": (spread / candle["close"]) * 10000 if candle["close"] > 0 else 0
                })
        
        return {
            "status": "success",
            "data": microstructure_data,
            "metadata": {
                "instrument_token": instrument_token,
                "hours": hours,
                "records": len(microstructure_data),
                "data_source": quality.source.value,
                "quality_metrics": {
                    "freshness": quality.freshness,
                    "completeness": quality.completeness,
                    "accuracy": quality.accuracy
                }
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting microstructure data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/quality-report")
async def get_data_quality_report():
    """
    Get comprehensive data quality report
    Shows cache status, API health, and recommendations
    """
    try:
        smart_service = get_smart_data_service()
        report = await smart_service.get_data_quality_report()
        
        return {
            "status": "success",
            "data": report
        }
        
    except Exception as e:
        logger.error(f"Error getting quality report: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/market-session")
async def get_market_session():
    """
    Get current market session information
    Helps frontend determine data strategy
    """
    try:
        smart_service = get_smart_data_service()
        session = smart_service.get_current_market_session()
        
        return {
            "status": "success",
            "data": {
                "session": session.value,
                "is_live": session.name == "LIVE",
                "timestamp": datetime.now().isoformat(),
                "recommended_strategy": {
                    "LIVE": "Use live API with cache backup",
                    "AFTER_HOURS": "Use cache with historical fallback",
                    "PRE_MARKET": "Use cache with historical fallback", 
                    "WEEKEND": "Use cache with generated historical"
                }.get(session.name, "Use cache with fallback")
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting market session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/preload-cache")
async def preload_smart_cache(
    instrument_tokens: list[int],
    days: int = Query(default=90, description="Days to preload")
):
    """
    Preload smart cache for multiple instruments
    Optimizes performance for frequently used data
    """
    try:
        smart_service = get_smart_data_service()
        
        results = []
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        for token in instrument_tokens:
            try:
                # Preload multiple intervals
                for interval in ["day", "hour", "5minute"]:
                    result = await smart_service.get_smart_historical_data(
                        instrument_token=token,
                        symbol=f"TOKEN_{token}",
                        interval=interval,
                        days=days,
                        force_live=False  # Use cache/historical for preloading
                    )
                    
                    data, quality = result
                    
                    results.append({
                        "instrument_token": token,
                        "interval": interval,
                        "records": len(data),
                        "quality": quality.source.value,
                        "status": "success"
                    })
                    
            except Exception as e:
                results.append({
                    "instrument_token": token,
                    "status": "error",
                    "error": str(e)
                })
        
        return {
            "status": "success",
            "data": results,
            "summary": {
                "total_operations": len(results),
                "successful": len([r for r in results if r.get("status") == "success"]),
                "failed": len([r for r in results if r.get("status") == "error"])
            }
        }
        
    except Exception as e:
        logger.error(f"Error preloading cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))
