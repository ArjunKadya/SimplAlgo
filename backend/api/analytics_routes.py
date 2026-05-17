"""
Analytics API Routes for Performance Metrics and Insights
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from ..services.signal_storage_service import SignalStorageService

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
signal_storage = SignalStorageService()

@router.get("/analytics/portfolio")
async def get_portfolio_analytics():
    """
    Get comprehensive portfolio analytics
    """
    try:
        # Get signal summary for portfolio metrics
        summary = signal_storage.get_signal_summary()
        
        # Calculate portfolio metrics based on stored signals
        total_signals = summary.get('total_signals', 0)
        active_signals = summary.get('active_signals', 0)
        
        # Mock portfolio analytics (would be calculated from actual portfolio data)
        return {
            'total_value': 1000000,  # Mock value
            'day_pnl': summary.get('total_pnl', 0) * 0.1,  # Estimate daily P&L
            'day_pnl_percent': 0.5,
            'unrealized_pnl': summary.get('total_pnl', 0) * 0.7,
            'realized_pnl': summary.get('total_pnl', 0) * 0.3,
            'positions_count': active_signals,
            'winning_positions': int(total_signals * 0.6),
            'losing_positions': int(total_signals * 0.4),
            'win_rate': 0.6,
            'avg_holding_period': 120,  # minutes
            'max_drawdown': 0.15,
            'sharpe_ratio': 1.8,
            'sortino_ratio': 2.2,
            'calmar_ratio': 1.5,
            'var_95': 0.02,
            'beta': 0.8,
            'alpha': 0.05
        }
        
    except Exception as e:
        logger.error(f"Error getting portfolio analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/strategies/comparison")
async def get_strategy_comparison(timeframe: str = Query('month')):
    """
    Get strategy comparison analytics
    """
    try:
        # Get all strategies from signal storage
        all_strategies = ['master_signal_generator', 'alpha158', 'volatility_prediction', 'regime_detection']
        
        strategies = []
        for strategy_name in all_strategies:
            strategy_signals = signal_storage.get_strategy_signals(
                strategy_name=strategy_name,
                limit=100
            )
            
            total_signals = len(strategy_signals)
            if total_signals > 0:
                # Calculate basic metrics
                total_confidence = sum(s.get('confidence', 0) for s in strategy_signals)
                avg_confidence = total_confidence / total_signals
                
                strategies.append({
                    'name': strategy_name,
                    'total_signals': total_signals,
                    'success_rate': 0.65,  # Mock success rate
                    'avg_confidence': avg_confidence,
                    'total_pnl': total_signals * 500,  # Mock P&L
                    'avg_pnl_per_trade': 500,
                    'max_drawdown': 0.12,
                    'sharpe_ratio': 1.5,
                    'win_rate': 0.65,
                    'avg_holding_period': 90,
                    'recent_performance': 0.08,
                    'risk_score': 0.3,
                    'reliability_score': avg_confidence
                })
        
        return {
            'strategies': strategies,
            'comparison_metrics': {
                'best_performer': strategies[0]['name'] if strategies else '',
                'most_consistent': strategies[0]['name'] if strategies else '',
                'lowest_risk': strategies[0]['name'] if strategies else '',
                'highest_sharpe': strategies[0]['name'] if strategies else ''
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting strategy comparison: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/risk")
async def get_risk_analytics():
    """
    Get risk analytics
    """
    try:
        return {
            'portfolio_risk': {
                'total_var': 0.025,
                'component_var': {
                    'NIFTY': 0.015,
                    'BANKNIFTY': 0.010
                },
                'concentration_risk': 0.2,
                'correlation_risk': 0.15,
                'liquidity_risk': 0.05
            },
            'position_risks': [
                {
                    'symbol': 'NIFTY',
                    'position_size': 500000,
                    'var_contribution': 0.015,
                    'beta': 1.0,
                    'volatility': 0.18,
                    'risk_score': 0.3
                },
                {
                    'symbol': 'BANKNIFTY',
                    'position_size': 300000,
                    'var_contribution': 0.010,
                    'beta': 1.2,
                    'volatility': 0.22,
                    'risk_score': 0.4
                }
            ],
            'risk_limits': {
                'daily_var_limit': 0.03,
                'max_position_size': 1000000,
                'max_correlation': 0.8,
                'current_utilization': 0.75
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting risk analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/market")
async def get_market_analytics():
    """
    Get market analytics
    """
    try:
        return {
            'market_overview': {
                'trend_direction': 'BULLISH',
                'trend_strength': 0.7,
                'volatility_regime': 'MEDIUM',
                'market_regime': 'TRENDING',
                'sentiment_score': 0.6
            },
            'sector_performance': [
                {
                    'sector': 'Technology',
                    'performance': 0.08,
                    'relative_strength': 0.75,
                    'momentum_score': 0.65
                },
                {
                    'sector': 'Banking',
                    'performance': 0.05,
                    'relative_strength': 0.60,
                    'momentum_score': 0.55
                },
                {
                    'sector': 'Energy',
                    'performance': -0.02,
                    'relative_strength': 0.40,
                    'momentum_score': 0.30
                }
            ],
            'correlations': {
                'NIFTY': {'BANKNIFTY': 0.85, 'SENSEX': 0.95},
                'BANKNIFTY': {'NIFTY': 0.85, 'SENSEX': 0.80}
            },
            'volatility_surface': [
                {
                    'strike': 18000,
                    'expiry': '2024-02-01',
                    'implied_vol': 0.18,
                    'historical_vol': 0.16,
                    'vol_smile': 0.02
                },
                {
                    'strike': 18500,
                    'expiry': '2024-02-01',
                    'implied_vol': 0.17,
                    'historical_vol': 0.16,
                    'vol_smile': 0.01
                }
            ]
        }
        
    except Exception as e:
        logger.error(f"Error getting market analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/performance/chart")
async def get_performance_chart(period: str = Query('month')):
    """
    Get performance chart data
    """
    try:
        # Generate mock performance data
        days = 30 if period == 'month' else 90 if period == 'quarter' else 365
        
        equity_curve = []
        monthly_returns = []
        rolling_metrics = []
        
        base_value = 1000000
        for i in range(days):
            date = (datetime.now() - timedelta(days=days-i)).strftime('%Y-%m-%d')
            portfolio_value = base_value * (1 + i * 0.001)  # Mock growth
            benchmark_value = base_value * (1 + i * 0.0005)  # Mock benchmark
            drawdown = max(0, (base_value * 1.1 - portfolio_value) / (base_value * 1.1))
            
            equity_curve.append({
                'date': date,
                'portfolio_value': portfolio_value,
                'benchmark_value': benchmark_value,
                'drawdown': drawdown
            })
        
        # Generate monthly returns
        for i in range(min(12, days // 30)):
            month = (datetime.now() - timedelta(days=30*i)).strftime('%Y-%m')
            monthly_returns.append({
                'month': month,
                'return_pct': 0.02 + i * 0.001,  # Mock returns
                'benchmark_return_pct': 0.015 + i * 0.0005
            })
        
        # Generate rolling metrics
        for i in range(0, days, 7):  # Weekly data points
            date = (datetime.now() - timedelta(days=days-i)).strftime('%Y-%m-%d')
            rolling_metrics.append({
                'date': date,
                'sharpe_ratio': 1.5 + i * 0.01,
                'max_drawdown': 0.05 + i * 0.001,
                'win_rate': 0.6 + i * 0.002
            })
        
        return {
            'equity_curve': equity_curve,
            'monthly_returns': monthly_returns,
            'rolling_metrics': rolling_metrics
        }
        
    except Exception as e:
        logger.error(f"Error getting performance chart: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
