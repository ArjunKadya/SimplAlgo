/**
 * Trading API Module
 * Consolidates all trading functionality from various API files
 */

import { apiClient, unwrapApiResponse } from './client';
import type {
  Order,
  OrderRequest,
  Position,
  Holding,
  Trade,
  OrderBook,
  Portfolio,
  Margin,
  OrderModifyRequest,
  GTTOrder,
  GTTRequest,
} from './types';

// ================================
// TRADING ENDPOINTS
// ================================

export class TradingApi {

  // ORDER MANAGEMENT
  // ================================

  /**
   * Place a new order
   */
  async placeOrder(orderData: OrderRequest): Promise<{ order_id: string }> {
    const response = await apiClient.post<{ order_id: string }>('/orders/regular', orderData);
    return unwrapApiResponse(response);
  }

  /**
   * Modify an existing order
   */
  async modifyOrder(orderId: string, modifications: OrderModifyRequest): Promise<{ order_id: string }> {
    const response = await apiClient.put<{ order_id: string }>(`/orders/regular/${orderId}`, modifications);
    return unwrapApiResponse(response);
  }

  /**
   * Cancel an order
   */
  async cancelOrder(orderId: string, variety: string = 'regular'): Promise<{ order_id: string }> {
    const response = await apiClient.delete<{ order_id: string }>(`/orders/${variety}/${orderId}`);
    return unwrapApiResponse(response);
  }

  /**
   * Get all orders
   */
  async getOrders(): Promise<Order[]> {
    const response = await apiClient.get<Order[]>('/orders');
    return unwrapApiResponse(response);
  }

  /**
   * Get order history for a specific order
   */
  async getOrderHistory(orderId: string): Promise<Order[]> {
    const response = await apiClient.get<Order[]>(`/orders/${orderId}`);
    return unwrapApiResponse(response);
  }

  /**
   * Get orderbook (all pending orders)
   */
  async getOrderBook(): Promise<OrderBook> {
    const orders = await this.getOrders();
    const pending = orders.filter(order => 
      ['OPEN', 'TRIGGER PENDING', 'VALIDATION PENDING'].includes(order.status)
    );
    const completed = orders.filter(order => 
      ['COMPLETE'].includes(order.status)
    );
    const cancelled = orders.filter(order => 
      ['CANCELLED', 'REJECTED'].includes(order.status)
    );

    return {
      pending,
      completed,
      cancelled,
    };
  }

  // PORTFOLIO MANAGEMENT
  // ================================

  /**
   * Get current positions
   */
  async getPositions(): Promise<{
    net: Position[];
    day: Position[];
  }> {
    const response = await apiClient.get<{
      net: Position[];
      day: Position[];
    }>('/portfolio/positions');
    return unwrapApiResponse(response);
  }

  /**
   * Get holdings
   */
  async getHoldings(): Promise<Holding[]> {
    const response = await apiClient.get<Holding[]>('/portfolio/holdings');
    return unwrapApiResponse(response);
  }

  /**
   * Convert position (e.g., MIS to CNC)
   */
  async convertPosition(data: {
    exchange: string;
    tradingsymbol: string;
    transaction_type: 'BUY' | 'SELL';
    position_type: 'day' | 'overnight';
    quantity: number;
    old_product: string;
    new_product: string;
  }): Promise<boolean> {
    const response = await apiClient.put<boolean>('/portfolio/positions', data);
    return unwrapApiResponse(response);
  }

  /**
   * Get trades for the day
   */
  async getTrades(): Promise<Trade[]> {
    const response = await apiClient.get<Trade[]>('/trades');
    return unwrapApiResponse(response);
  }

  /**
   * Get portfolio summary with P&L
   */
  async getPortfolioSummary(): Promise<Portfolio> {
    try {
      const [positions, holdings] = await Promise.all([
        this.getPositions(),
        this.getHoldings(),
      ]);

      const totalPnl = positions.net.reduce((sum, pos) => sum + (pos.pnl || 0), 0);
      const totalValue = holdings.reduce((sum, holding) => 
        sum + (holding.quantity * holding.last_price), 0
      );
      const totalInvestment = holdings.reduce((sum, holding) => 
        sum + (holding.quantity * holding.average_price), 0
      );

      return {
        total_pnl: totalPnl,
        total_value: totalValue,
        total_investment: totalInvestment,
        day_pnl: positions.day.reduce((sum, pos) => sum + (pos.pnl || 0), 0),
        positions: positions.net,
        holdings,
      };
    } catch (error) {
      console.error('Error fetching portfolio summary:', error);
      return {
        total_pnl: 0,
        total_value: 0,
        total_investment: 0,
        day_pnl: 0,
        positions: [],
        holdings: [],
      };
    }
  }

  // MARGIN AND FUNDS
  // ================================

  /**
   * Get margin details
   */
  async getMargins(): Promise<Margin> {
    const response = await apiClient.get<Margin>('/user/margins');
    return unwrapApiResponse(response);
  }

  /**
   * Get margin required for an order
   */
  async getOrderMargin(orders: OrderRequest[]): Promise<any> {
    const response = await apiClient.post<any>('/margins/orders', orders);
    return unwrapApiResponse(response);
  }

  /**
   * Get basket margin for multiple orders
   */
  async getBasketMargin(orders: OrderRequest[], consider_positions: boolean = true): Promise<any> {
    const response = await apiClient.post<any>('/margins/basket', {
      orders,
      consider_positions,
    });
    return unwrapApiResponse(response);
  }

  // GTT (Good Till Triggered) ORDERS
  // ================================

  /**
   * Place GTT order
   */
  async placeGTT(gttData: GTTRequest): Promise<{ trigger_id: string }> {
    const response = await apiClient.post<{ trigger_id: string }>('/gtt/triggers', gttData);
    return unwrapApiResponse(response);
  }

  /**
   * Get all GTT orders
   */
  async getGTTs(): Promise<GTTOrder[]> {
    const response = await apiClient.get<GTTOrder[]>('/gtt/triggers');
    return unwrapApiResponse(response);
  }

  /**
   * Get specific GTT order
   */
  async getGTT(triggerId: string): Promise<GTTOrder> {
    const response = await apiClient.get<GTTOrder>(`/gtt/triggers/${triggerId}`);
    return unwrapApiResponse(response);
  }

  /**
   * Modify GTT order
   */
  async modifyGTT(triggerId: string, gttData: Partial<GTTRequest>): Promise<{ trigger_id: string }> {
    const response = await apiClient.put<{ trigger_id: string }>(`/gtt/triggers/${triggerId}`, gttData);
    return unwrapApiResponse(response);
  }

  /**
   * Cancel GTT order
   */
  async cancelGTT(triggerId: string): Promise<{ trigger_id: string }> {
    const response = await apiClient.delete<{ trigger_id: string }>(`/gtt/triggers/${triggerId}`);
    return unwrapApiResponse(response);
  }

  // ADVANCED TRADING FEATURES
  // ================================

  /**
   * Place bracket order
   */
  async placeBracketOrder(orderData: OrderRequest & {
    squareoff: number;
    stoploss: number;
    trailing_stoploss?: number;
  }): Promise<{ order_id: string }> {
    const response = await apiClient.post<{ order_id: string }>('/orders/bo', orderData);
    return unwrapApiResponse(response);
  }

  /**
   * Place cover order
   */
  async placeCoverOrder(orderData: OrderRequest & {
    trigger_price: number;
  }): Promise<{ order_id: string }> {
    const response = await apiClient.post<{ order_id: string }>('/orders/co', orderData);
    return unwrapApiResponse(response);
  }

  /**
   * Exit bracket/cover order
   */
  async exitOrder(orderId: string, parentOrderId?: string): Promise<{ order_id: string }> {
    const url = parentOrderId 
      ? `/orders/bo/${orderId}?parent_order_id=${parentOrderId}`
      : `/orders/bo/${orderId}`;
    const response = await apiClient.delete<{ order_id: string }>(url);
    return unwrapApiResponse(response);
  }

  // BULK OPERATIONS
  // ================================

  /**
   * Place multiple orders in bulk
   */
  async placeBulkOrders(orders: OrderRequest[]): Promise<Array<{
    order_id?: string;
    error?: string;
    status: 'success' | 'error';
  }>> {
    try {
      const results = await Promise.allSettled(
        orders.map(order => this.placeOrder(order))
      );

      return results.map((result, index) => {
        if (result.status === 'fulfilled') {
          return {
            order_id: result.value.order_id,
            status: 'success' as const,
          };
        } else {
          return {
            error: result.reason?.message || 'Unknown error',
            status: 'error' as const,
          };
        }
      });
    } catch (error) {
      console.error('Bulk order placement failed:', error);
      return orders.map(() => ({
        error: 'Bulk operation failed',
        status: 'error' as const,
      }));
    }
  }

  /**
   * Cancel multiple orders
   */
  async cancelBulkOrders(orderIds: string[]): Promise<Array<{
    order_id?: string;
    error?: string;
    status: 'success' | 'error';
  }>> {
    try {
      const results = await Promise.allSettled(
        orderIds.map(orderId => this.cancelOrder(orderId))
      );

      return results.map((result, index) => {
        if (result.status === 'fulfilled') {
          return {
            order_id: result.value.order_id,
            status: 'success' as const,
          };
        } else {
          return {
            error: result.reason?.message || 'Unknown error',
            status: 'error' as const,
          };
        }
      });
    } catch (error) {
      console.error('Bulk order cancellation failed:', error);
      return orderIds.map(() => ({
        error: 'Bulk operation failed',
        status: 'error' as const,
      }));
    }
  }
}

// ================================
// UTILITY FUNCTIONS
// ================================

/**
 * Calculate P&L for a position
 */
export function calculatePnL(
  quantity: number,
  buyPrice: number,
  sellPrice: number,
  transactionType: 'BUY' | 'SELL'
): {
  pnl: number;
  pnlPercent: number;
} {
  let pnl: number;
  
  if (transactionType === 'BUY') {
    pnl = quantity * (sellPrice - buyPrice);
  } else {
    pnl = quantity * (buyPrice - sellPrice);
  }
  
  const pnlPercent = buyPrice !== 0 ? (pnl / (quantity * buyPrice)) * 100 : 0;
  
  return {
    pnl: Number(pnl.toFixed(2)),
    pnlPercent: Number(pnlPercent.toFixed(2)),
  };
}

/**
 * Validate order parameters
 */
export function validateOrder(order: OrderRequest): string[] {
  const errors: string[] = [];
  
  if (!order.tradingsymbol) errors.push('Trading symbol is required');
  if (!order.exchange) errors.push('Exchange is required');
  if (!order.transaction_type) errors.push('Transaction type is required');
  if (!order.quantity || order.quantity <= 0) errors.push('Valid quantity is required');
  if (!order.product) errors.push('Product type is required');
  if (!order.order_type) errors.push('Order type is required');
  
  if (order.order_type !== 'MARKET' && !order.price) {
    errors.push('Price is required for non-market orders');
  }
  
  if (order.order_type === 'SL' || order.order_type === 'SL-M') {
    if (!order.trigger_price) {
      errors.push('Trigger price is required for stop loss orders');
    }
  }
  
  return errors;
}

/**
 * Get order status color
 */
export function getOrderStatusColor(status: string): string {
  const statusColors: Record<string, string> = {
    'COMPLETE': 'text-green-600',
    'OPEN': 'text-blue-600',
    'CANCELLED': 'text-gray-600',
    'REJECTED': 'text-red-600',
    'TRIGGER PENDING': 'text-yellow-600',
    'VALIDATION PENDING': 'text-orange-600',
  };
  
  return statusColors[status] || 'text-gray-600';
}

// ================================
// EXPORTS
// ================================

export const tradingApi = new TradingApi();
export default tradingApi;
