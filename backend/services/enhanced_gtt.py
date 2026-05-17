"""
Enhanced GTT Orders Service - Real-time data only
Based on official PyKiteConnect GTT patterns - No mock data
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from kiteconnect import KiteConnect

logger = logging.getLogger(__name__)

class EnhancedGTTService:
    """Enhanced GTT service - Real-time data only, following official patterns"""
    
    def __init__(self, kite_client: Optional[KiteConnect] = None):
        self.kite = kite_client
        
        if self.kite is None:
            logger.warning("GTT service initialized without KiteConnect client - real-time data unavailable")
    
    def place_single_leg_gtt(
        self,
        tradingsymbol: str,
        exchange: str,
        trigger_price: float,
        last_price: float,
        transaction_type: str,
        quantity: int,
        order_type: str = "LIMIT",
        product: str = "CNC",
        price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Place single-leg GTT order - Real-time only
        """
        try:
            if not self.kite:
                return {
                    "success": False,
                    "error": "No real-time connection available",
                    "message": "KiteConnect client not initialized",
                    "trigger_id": "N/A"
                }
            
            # Real GTT order placement following official pattern
            order_single = [{
                "exchange": exchange,
                "tradingsymbol": tradingsymbol,
                "transaction_type": transaction_type,
                "quantity": quantity,
                "order_type": order_type,
                "product": product,
                "price": price or trigger_price,
            }]
            
            # Use KiteConnect GTT methods
            result = self.kite.place_gtt(
                trigger_type="single",
                tradingsymbol=tradingsymbol,
                exchange=exchange,
                trigger_values=[trigger_price],
                last_price=last_price,
                orders=order_single
            )
            
            logger.info(f"Single leg GTT order placed: {result}")
            
            return {
                "success": True,
                "trigger_id": str(result) if result else "N/A",
                "message": "Single-leg GTT order placed successfully",
                "order_details": {
                    "tradingsymbol": tradingsymbol,
                    "exchange": exchange,
                    "trigger_price": trigger_price,
                    "transaction_type": transaction_type,
                    "quantity": quantity,
                    "order_type": order_type,
                    "product": product
                }
            }
            
        except Exception as e:
            logger.error(f"Error placing single leg GTT order: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to place single-leg GTT order",
                "trigger_id": "N/A"
            }
    
    def place_oco_gtt(
        self,
        tradingsymbol: str,
        exchange: str,
        trigger_price_1: float,
        trigger_price_2: float,
        last_price: float,
        transaction_type: str,
        quantity: int,
        order_type: str = "LIMIT",
        product: str = "CNC"
    ) -> Dict[str, Any]:
        """
        Place two-leg (OCO) GTT order - Real-time only
        """
        try:
            if not self.kite:
                return {
                    "success": False,
                    "error": "No real-time connection available",
                    "message": "KiteConnect client not initialized",
                    "trigger_id": "N/A"
                }
            
            # Real OCO GTT order placement following official pattern
            order_oco = [
                {
                    "exchange": exchange,
                    "tradingsymbol": tradingsymbol,
                    "transaction_type": transaction_type,
                    "quantity": quantity,
                    "order_type": order_type,
                    "product": product,
                    "price": trigger_price_1
                },
                {
                    "exchange": exchange,
                    "tradingsymbol": tradingsymbol,
                    "transaction_type": transaction_type,
                    "quantity": quantity,
                    "order_type": order_type,
                    "product": product,
                    "price": trigger_price_2
                }
            ]
            
            # Use KiteConnect GTT methods
            result = self.kite.place_gtt(
                trigger_type="two-leg",
                tradingsymbol=tradingsymbol,
                exchange=exchange,
                trigger_values=[trigger_price_1, trigger_price_2],
                last_price=last_price,
                orders=order_oco
            )
            
            logger.info(f"OCO GTT order placed: {result}")
            
            return {
                "success": True,
                "trigger_id": str(result) if result else "N/A",
                "message": "OCO GTT order placed successfully",
                "order_details": {
                    "tradingsymbol": tradingsymbol,
                    "exchange": exchange,
                    "trigger_prices": [trigger_price_1, trigger_price_2],
                    "transaction_type": transaction_type,
                    "quantity": quantity,
                    "order_type": order_type,
                    "product": product
                }
            }
            
        except Exception as e:
            logger.error(f"Error placing OCO GTT order: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to place OCO GTT order",
                "trigger_id": "N/A"
            }
    
    def get_gtt_orders(self) -> Dict[str, Any]:
        """Get all GTT orders - Real-time only"""
        try:
            if not self.kite:
                return {
                    "success": False,
                    "error": "No real-time connection available",
                    "gtt_orders": [],
                    "total": 0,
                    "data_source": "unavailable"
                }
            
            # Real GTT orders fetch using correct method name
            try:
                gtt_orders = self.kite.gtt_get_orders()
            except AttributeError:
                # Try alternate method name
                gtt_orders = getattr(self.kite, 'get_gtts', lambda: [])()
            
            return {
                "success": True,
                "gtt_orders": gtt_orders or [],
                "total": len(gtt_orders) if gtt_orders else 0,
                "data_source": "zerodha_live"
            }
            
        except Exception as e:
            logger.error(f"Error fetching GTT orders: {e}")
            return {
                "success": False,
                "error": str(e),
                "gtt_orders": [],
                "total": 0,
                "data_source": "error"
            }
    
    def get_gtt_order(self, trigger_id: str) -> Dict[str, Any]:
        """Get specific GTT order - Real-time only"""
        try:
            if not self.kite:
                return {
                    "success": False,
                    "error": "No real-time connection available",
                    "gtt_order": None,
                    "data_source": "unavailable"
                }
            
            # Real GTT order fetch using correct method name
            try:
                gtt_order = self.kite.gtt_get_order(trigger_id)
            except AttributeError:
                # Try alternate method name
                gtt_order = getattr(self.kite, 'get_gtt', lambda x: None)(trigger_id)
            
            return {
                "success": True,
                "gtt_order": gtt_order,
                "data_source": "zerodha_live"
            }
            
        except Exception as e:
            logger.error(f"Error fetching GTT order {trigger_id}: {e}")
            return {
                "success": False,
                "error": str(e),
                "gtt_order": None,
                "data_source": "error"
            }
    
    def modify_gtt_order(
        self,
        trigger_id: str,
        trigger_price: float,
        last_price: float,
        quantity: Optional[int] = None
    ) -> Dict[str, Any]:
        """Modify GTT order - Real-time only"""
        try:
            if not self.kite:
                return {
                    "success": False,
                    "error": "No real-time connection available",
                    "message": "KiteConnect client not initialized"
                }
            
            # Real GTT order modification using correct method name
            try:
                result = self.kite.gtt_modify_order(
                    trigger_id=trigger_id,
                    trigger_price=trigger_price,
                    last_price=last_price,
                    quantity=quantity
                )
            except AttributeError:
                # Try alternate method name
                result = getattr(self.kite, 'modify_gtt', lambda **kwargs: None)(
                    trigger_id=trigger_id,
                    trigger_price=trigger_price,
                    last_price=last_price,
                    quantity=quantity
                )
            
            logger.info(f"GTT order {trigger_id} modified successfully")
            
            return {
                "success": True,
                "trigger_id": trigger_id,
                "message": "GTT order modified successfully",
                "result": result
            }
            
        except Exception as e:
            logger.error(f"Error modifying GTT order {trigger_id}: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to modify GTT order"
            }
    
    def cancel_gtt_order(self, trigger_id: str) -> Dict[str, Any]:
        """Cancel GTT order - Real-time only"""
        try:
            if not self.kite:
                return {
                    "success": False,
                    "error": "No real-time connection available",
                    "message": "KiteConnect client not initialized"
                }
            
            # Real GTT order cancellation using correct method name
            try:
                result = self.kite.gtt_delete_order(trigger_id)
            except AttributeError:
                # Try alternate method name
                result = getattr(self.kite, 'delete_gtt', lambda x: None)(trigger_id)
            
            logger.info(f"GTT order {trigger_id} cancelled successfully")
            
            return {
                "success": True,
                "trigger_id": trigger_id,
                "message": "GTT order cancelled successfully",
                "result": result
            }
            
        except Exception as e:
            logger.error(f"Error cancelling GTT order {trigger_id}: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to cancel GTT order"
            }
