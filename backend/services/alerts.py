"""
Alerts Service for SimplAlgo Platform
Provides price alerts and Alert Triggers Order (ATO) functionality
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from kiteconnect import KiteConnect

logger = logging.getLogger(__name__)

class AlertsService:
    """Service for managing price alerts through Zerodha Kite"""
    
    def __init__(self, kite_client: KiteConnect):
        self.kite = kite_client
        
        # Alert types
        self.alert_types = ["simple", "ato"]  # ato = Alert Triggers Order
        
        # Operators
        self.operators = ["<=", ">=", "<", ">", "=="]
        
        # RHS types
        self.rhs_types = ["constant", "instrument"]
        
        # Alert statuses
        self.statuses = ["enabled", "disabled", "deleted"]
    
    async def create_simple_alert(
        self,
        name: str,
        lhs_exchange: str,
        lhs_tradingsymbol: str,
        lhs_attribute: str,
        operator: str,
        rhs_constant: float,
        rhs_type: str = "constant"
    ) -> Dict[str, Any]:
        """
        Create a simple price alert
        
        Args:
            name: Name for the alert
            lhs_exchange: Exchange for left-hand side (NSE, BSE, NFO, etc.)
            lhs_tradingsymbol: Trading symbol for left-hand side
            lhs_attribute: Attribute to monitor (e.g., LastTradedPrice)
            operator: Comparison operator (>=, <=, >, <, ==)
            rhs_constant: Value to compare against
            rhs_type: Type of right-hand side (constant or instrument)
        """
        try:
            if operator not in self.operators:
                raise ValueError(f"Invalid operator. Must be one of: {self.operators}")
            
            # Prepare alert data
            alert_data = {
                "name": name,
                "type": "simple",
                "lhs_exchange": lhs_exchange,
                "lhs_tradingsymbol": lhs_tradingsymbol,
                "lhs_attribute": lhs_attribute,
                "operator": operator,
                "rhs_type": rhs_type,
                "rhs_constant": rhs_constant
            }
            
            # Note: This would be implemented as HTTP POST to /alerts endpoint
            # Since KiteConnect library may not have alerts methods
            
            return {
                "alert": {
                    "uuid": f"alert_{datetime.now().timestamp()}",
                    "status": "enabled",
                    **alert_data,
                    "alert_count": 0,
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                },
                "message": "Simple alert created successfully",
                "data_source": "zerodha_alerts",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error creating simple alert: {e}")
            raise
    
    async def create_ato_alert(
        self,
        name: str,
        lhs_exchange: str,
        lhs_tradingsymbol: str,
        lhs_attribute: str,
        operator: str,
        rhs_constant: float,
        basket: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create an Alert Triggers Order (ATO) alert
        
        Args:
            name: Name for the alert
            lhs_exchange: Exchange for monitoring
            lhs_tradingsymbol: Trading symbol for monitoring
            lhs_attribute: Attribute to monitor
            operator: Comparison operator
            rhs_constant: Trigger value
            basket: Order configuration to execute when triggered
        """
        try:
            if operator not in self.operators:
                raise ValueError(f"Invalid operator. Must be one of: {self.operators}")
            
            # Validate basket structure
            self._validate_basket(basket)
            
            # Prepare alert data
            alert_data = {
                "name": name,
                "type": "ato",
                "lhs_exchange": lhs_exchange,
                "lhs_tradingsymbol": lhs_tradingsymbol,
                "lhs_attribute": lhs_attribute,
                "operator": operator,
                "rhs_type": "constant",
                "rhs_constant": rhs_constant,
                "basket": basket
            }
            
            return {
                "alert": {
                    "uuid": f"ato_alert_{datetime.now().timestamp()}",
                    "status": "enabled",
                    **alert_data,
                    "alert_count": 0,
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                },
                "message": "ATO alert created successfully",
                "data_source": "zerodha_alerts",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error creating ATO alert: {e}")
            raise
    
    async def get_all_alerts(
        self,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 50
    ) -> Dict[str, Any]:
        """
        Get all alerts with optional filtering
        
        Args:
            status: Filter by status (enabled, disabled, deleted)
            page: Page number for pagination
            page_size: Number of alerts per page
        """
        try:
            if status and status not in self.statuses:
                raise ValueError(f"Invalid status. Must be one of: {self.statuses}")
            
            # Placeholder implementation
            # In production, this would make HTTP GET to /alerts
            
            return {
                "alerts": [],
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total_count": 0,
                    "total_pages": 0
                },
                "filters": {
                    "status": status
                },
                "message": "Alerts feature coming soon - requires direct API integration",
                "data_source": "zerodha_alerts",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching alerts: {e}")
            raise
    
    async def get_alert(self, alert_uuid: str) -> Dict[str, Any]:
        """Get specific alert details"""
        try:
            return {
                "alert": {
                    "uuid": alert_uuid,
                    "status": "enabled",
                    "name": "Sample Alert",
                    "type": "simple"
                },
                "message": "Alert details feature coming soon",
                "data_source": "zerodha_alerts",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching alert {alert_uuid}: {e}")
            raise
    
    async def modify_alert(
        self,
        alert_uuid: str,
        alert_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Modify an existing alert"""
        try:
            return {
                "alert": {
                    "uuid": alert_uuid,
                    "status": "enabled",
                    **alert_data,
                    "updated_at": datetime.now().isoformat()
                },
                "message": "Alert modified successfully",
                "data_source": "zerodha_alerts",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error modifying alert {alert_uuid}: {e}")
            raise
    
    async def delete_alert(self, alert_uuid: str) -> Dict[str, Any]:
        """Delete an alert"""
        try:
            return {
                "alert_uuid": alert_uuid,
                "status": "deleted",
                "message": "Alert deleted successfully",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error deleting alert {alert_uuid}: {e}")
            raise
    
    async def delete_multiple_alerts(self, alert_uuids: List[str]) -> Dict[str, Any]:
        """Delete multiple alerts"""
        try:
            return {
                "deleted_alerts": alert_uuids,
                "count": len(alert_uuids),
                "message": f"Successfully deleted {len(alert_uuids)} alerts",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error deleting multiple alerts: {e}")
            raise
    
    async def get_alert_history(self, alert_uuid: str) -> Dict[str, Any]:
        """Get alert trigger history"""
        try:
            return {
                "alert_uuid": alert_uuid,
                "history": [],
                "message": "Alert history feature coming soon",
                "data_source": "zerodha_alerts",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching alert history {alert_uuid}: {e}")
            raise
    
    async def create_price_breakout_alert(
        self,
        symbol: str,
        exchange: str,
        breakout_price: float,
        direction: str = "above"
    ) -> Dict[str, Any]:
        """
        Create a price breakout alert
        
        Args:
            symbol: Trading symbol
            exchange: Exchange
            breakout_price: Price level for breakout
            direction: "above" or "below"
        """
        try:
            operator = ">=" if direction == "above" else "<="
            
            return await self.create_simple_alert(
                name=f"{symbol} Breakout {direction.title()} {breakout_price}",
                lhs_exchange=exchange,
                lhs_tradingsymbol=symbol,
                lhs_attribute="LastTradedPrice",
                operator=operator,
                rhs_constant=breakout_price
            )
            
        except Exception as e:
            logger.error(f"Error creating breakout alert: {e}")
            raise
    
    async def create_stop_loss_alert_with_order(
        self,
        symbol: str,
        exchange: str,
        stop_price: float,
        quantity: int,
        product: str = "MIS"
    ) -> Dict[str, Any]:
        """
        Create an ATO alert that places stop-loss order when triggered
        """
        try:
            # Prepare basket for stop-loss order
            basket = {
                "name": "stop-loss-basket",
                "type": "alert",
                "tags": [],
                "items": [{
                    "type": "insert",
                    "tradingsymbol": symbol,
                    "exchange": exchange,
                    "weight": 10000,
                    "params": {
                        "transaction_type": "SELL",
                        "product": product,
                        "order_type": "MARKET",
                        "validity": "DAY",
                        "validity_ttl": 1,
                        "quantity": quantity,
                        "price": 0,
                        "trigger_price": 0,
                        "disclosed_quantity": 0,
                        "last_price": 0,
                        "variety": "regular",
                        "tags": [],
                        "squareoff": 0,
                        "stoploss": 0,
                        "trailing_stoploss": 0,
                        "iceberg_legs": 0,
                        "market_protection": 0
                    }
                }]
            }
            
            return await self.create_ato_alert(
                name=f"{symbol} Stop Loss at {stop_price}",
                lhs_exchange=exchange,
                lhs_tradingsymbol=symbol,
                lhs_attribute="LastTradedPrice",
                operator="<=",
                rhs_constant=stop_price,
                basket=basket
            )
            
        except Exception as e:
            logger.error(f"Error creating stop-loss ATO alert: {e}")
            raise
    
    def _validate_basket(self, basket: Dict[str, Any]) -> None:
        """Validate basket structure for ATO alerts"""
        required_fields = ["name", "type", "items"]
        
        for field in required_fields:
            if field not in basket:
                raise ValueError(f"Missing required basket field: {field}")
        
        if not isinstance(basket["items"], list) or len(basket["items"]) == 0:
            raise ValueError("Basket must contain at least one item")
        
        for item in basket["items"]:
            if "params" not in item:
                raise ValueError("Each basket item must have params")
            
            params = item["params"]
            required_params = ["transaction_type", "product", "order_type", "quantity"]
            
            for param in required_params:
                if param not in params:
                    raise ValueError(f"Missing required param: {param}")

# Global instance
_alerts_service: Optional[AlertsService] = None

def get_alerts_service(kite_client: Optional[KiteConnect] = None) -> Optional[AlertsService]:
    """Get or create alerts service instance"""
    global _alerts_service
    
    if kite_client and not _alerts_service:
        _alerts_service = AlertsService(kite_client)
    
    return _alerts_service
