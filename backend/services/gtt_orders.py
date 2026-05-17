"""
GTT (Good Till Triggered) Orders Service for SimplAlgo Platform
Provides advanced order management with trigger conditions
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from kiteconnect import KiteConnect

logger = logging.getLogger(__name__)

class GTTOrdersService:
    """Service for managing GTT orders through Zerodha Kite"""
    
    def __init__(self, kite_client: KiteConnect):
        self.kite = kite_client
        
        # GTT types
        self.gtt_types = ["single", "two-leg"]
        
        # Order types
        self.order_types = ["LIMIT", "MARKET", "SL", "SL-M"]
        
        # Transaction types
        self.transaction_types = ["BUY", "SELL"]
        
        # Products
        self.products = ["CNC", "MIS", "NRML"]
    
    async def place_single_trigger(
        self,
        exchange: str,
        tradingsymbol: str,
        trigger_price: float,
        last_price: float,
        order_details: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Place a single trigger GTT order
        
        Args:
            exchange: Exchange (NSE, BSE, NFO, etc.)
            tradingsymbol: Trading symbol
            trigger_price: Price at which to trigger
            last_price: Current last price
            order_details: Order configuration
        """
        try:
            # Validate order details
            self._validate_order_details(order_details)
            
            # Prepare condition
            condition = {
                "exchange": exchange,
                "tradingsymbol": tradingsymbol,
                "trigger_values": [trigger_price],
                "last_price": last_price
            }
            
            # Prepare orders list
            orders = [order_details]
            
            # Place GTT
            response = self.kite.place_gtt(
                trigger_type="single",
                tradingsymbol=tradingsymbol,
                exchange=exchange,
                trigger_values=[trigger_price],
                last_price=last_price,
                orders=orders
            )
            
            return {
                "trigger_id": response.get("trigger_id") if isinstance(response, dict) else str(response),
                "type": "single",
                "status": "placed",
                "condition": condition,
                "orders": orders,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error placing single trigger GTT: {e}")
            raise
    
    async def place_two_leg_trigger(
        self,
        exchange: str,
        tradingsymbol: str,
        trigger_prices: List[float],
        last_price: float,
        orders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Place a two-leg GTT order (OCO - One Cancels Other)
        
        Args:
            exchange: Exchange
            tradingsymbol: Trading symbol
            trigger_prices: Two trigger prices [lower, upper]
            last_price: Current last price
            orders: Two order configurations
        """
        try:
            if len(trigger_prices) != 2:
                raise ValueError("Two-leg GTT requires exactly 2 trigger prices")
            
            if len(orders) != 2:
                raise ValueError("Two-leg GTT requires exactly 2 orders")
            
            # Validate both orders
            for order in orders:
                self._validate_order_details(order)
            
            # Prepare condition
            condition = {
                "exchange": exchange,
                "tradingsymbol": tradingsymbol,
                "trigger_values": trigger_prices,
                "last_price": last_price
            }
            
            # Place GTT
            response = self.kite.place_gtt(
                trigger_type="two-leg",
                tradingsymbol=tradingsymbol,
                exchange=exchange,
                trigger_values=trigger_prices,
                last_price=last_price,
                orders=orders
            )
            
            return {
                "trigger_id": response.get("trigger_id") if isinstance(response, dict) else str(response),
                "type": "two-leg",
                "status": "placed",
                "condition": condition,
                "orders": orders,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error placing two-leg trigger GTT: {e}")
            raise
    
    async def get_all_gtt_orders(self) -> Dict[str, Any]:
        """Get all GTT orders"""
        try:
            # Note: Using REST API calls since KiteConnect library may not have all GTT methods
            # This would be implemented as HTTP requests to the GTT endpoints
            
            # Placeholder implementation - in production this would make HTTP requests
            # to https://api.kite.trade/gtt/triggers
            
            return {
                "gtt_orders": [],
                "total_count": 0,
                "data_source": "zerodha_gtt",
                "message": "GTT orders feature coming soon - requires direct API integration",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching GTT orders: {e}")
            raise
    
    async def get_gtt_order(self, trigger_id: str) -> Dict[str, Any]:
        """Get specific GTT order details"""
        try:
            # Placeholder implementation
            return {
                "gtt_order": {"id": trigger_id, "status": "pending"},
                "data_source": "zerodha_gtt",
                "message": "GTT order details feature coming soon",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching GTT order {trigger_id}: {e}")
            raise
    
    async def modify_gtt_order(
        self,
        trigger_id: str,
        trigger_type: str,
        condition: Dict[str, Any],
        orders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Modify an existing GTT order"""
        try:
            # Validate orders
            for order in orders:
                self._validate_order_details(order)
            
            # Placeholder implementation
            return {
                "trigger_id": trigger_id,
                "status": "modified",
                "message": "GTT modification feature coming soon",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error modifying GTT order {trigger_id}: {e}")
            raise
    
    async def cancel_gtt_order(self, trigger_id: str) -> Dict[str, Any]:
        """Cancel a GTT order"""
        try:
            # Placeholder implementation
            return {
                "trigger_id": trigger_id,
                "status": "cancelled",
                "message": "GTT cancellation feature coming soon",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error cancelling GTT order {trigger_id}: {e}")
            raise
    
    async def create_stop_loss_gtt(
        self,
        exchange: str,
        tradingsymbol: str,
        quantity: int,
        buy_price: float,
        stop_loss_price: float,
        target_price: float,
        product: str = "MIS"
    ) -> Dict[str, Any]:
        """
        Create a comprehensive stop-loss GTT with target
        This creates a two-leg GTT for risk management
        """
        try:
            # Prepare orders
            stop_loss_order = {
                "exchange": exchange,
                "tradingsymbol": tradingsymbol,
                "transaction_type": "SELL",
                "quantity": quantity,
                "order_type": "LIMIT",
                "product": product,
                "price": stop_loss_price
            }
            
            target_order = {
                "exchange": exchange,
                "tradingsymbol": tradingsymbol,
                "transaction_type": "SELL",
                "quantity": quantity,
                "order_type": "LIMIT",
                "product": product,
                "price": target_price
            }
            
            # Trigger prices: [stop_loss, target]
            trigger_prices = [stop_loss_price, target_price]
            
            return await self.place_two_leg_trigger(
                exchange=exchange,
                tradingsymbol=tradingsymbol,
                trigger_prices=trigger_prices,
                last_price=buy_price,
                orders=[stop_loss_order, target_order]
            )
            
        except Exception as e:
            logger.error(f"Error creating stop-loss GTT: {e}")
            raise
    
    def _validate_order_details(self, order: Dict[str, Any]) -> None:
        """Validate order details"""
        required_fields = ["exchange", "tradingsymbol", "transaction_type", "quantity", "order_type", "product"]
        
        for field in required_fields:
            if field not in order:
                raise ValueError(f"Missing required field: {field}")
        
        if order["transaction_type"] not in self.transaction_types:
            raise ValueError(f"Invalid transaction_type. Must be one of: {self.transaction_types}")
        
        if order["order_type"] not in self.order_types:
            raise ValueError(f"Invalid order_type. Must be one of: {self.order_types}")
        
        if order["product"] not in self.products:
            raise ValueError(f"Invalid product. Must be one of: {self.products}")
        
        if order["order_type"] == "LIMIT" and "price" not in order:
            raise ValueError("LIMIT orders require price field")

# Global instance
_gtt_service: Optional[GTTOrdersService] = None

def get_gtt_service(kite_client: Optional[KiteConnect] = None) -> Optional[GTTOrdersService]:
    """Get or create GTT orders service instance"""
    global _gtt_service
    
    if kite_client and not _gtt_service:
        _gtt_service = GTTOrdersService(kite_client)
    
    return _gtt_service
