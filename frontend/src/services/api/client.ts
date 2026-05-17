// ================================
// API CLIENT UTILITIES
// ================================
// Extracted from index.ts to avoid circular dependencies

import { ErrorResponse } from './types';

interface ApiRequestConfig {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH';
  headers?: Record<string, string>;
  body?: any;
  timeout?: number;
}

interface ApiResponse<T = any> {
  data: T;
  status: number;
  statusText: string;
  headers: Record<string, string>;
}

// ================================
// ERROR HANDLING
// ================================

export class ApiError extends Error {
  public status: number;
  public response?: ErrorResponse;

  constructor(message: string, status: number, response?: ErrorResponse) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.response = response;
  }

  isNetworkError(): boolean {
    return this.status === 0;
  }

  isAuthError(): boolean {
    return this.status === 401 || this.status === 403;
  }

  isServerError(): boolean {
    return this.status >= 500;
  }
}

// ================================
// API CLIENT
// ================================

class ApiClient {
  private baseURL: string;
  private timeout: number;

  constructor(baseURL: string, timeout: number = 30000) {
    this.baseURL = baseURL;
    this.timeout = timeout;
  }

  private async makeRequest<T>(url: string, config: ApiRequestConfig = {}): Promise<ApiResponse<T>> {
    const {
      method = 'GET',
      headers = {},
      body,
      timeout = this.timeout
    } = config;

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);

    try {
      const fullUrl = url.startsWith('http') ? url : `${this.baseURL}${url}`;
      
      const fetchConfig: RequestInit = {
        method,
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
          ...headers,
        },
        signal: controller.signal,
      };

      if (body && method !== 'GET') {
        fetchConfig.body = typeof body === 'string' ? body : JSON.stringify(body);
      }

      const response = await fetch(fullUrl, fetchConfig);
      
      if (!response.ok) {
        // Handle HTTP errors
        const errorData: ErrorResponse = await response.json().catch(() => ({
          status: 'error' as const,
          message: `HTTP ${response.status}: ${response.statusText}`,
          error_type: 'HTTP_ERROR',
          api_version: '3.0',
        }));
        
        throw new ApiError(errorData.message, response.status, errorData);
      }

      let data: T;
      const contentType = response.headers.get('content-type');
      if (contentType && contentType.includes('application/json')) {
        const jsonData = await response.json();
        // Handle API response format
        data = jsonData.data !== undefined ? jsonData.data : jsonData;
      } else {
        data = await response.text() as unknown as T;
      }

      const result: ApiResponse<T> = {
        data,
        status: response.status,
        statusText: response.statusText,
        headers: Object.fromEntries(response.headers.entries()),
      };

      return result;
    } catch (error) {
      if (error instanceof Error && error.name === 'AbortError') {
        throw new ApiError('Request timeout', 0);
      }
      if (error instanceof ApiError) {
        throw error;
      }
      throw new ApiError(
        error instanceof Error ? error.message : 'Network request failed',
        0
      );
    } finally {
      clearTimeout(timeoutId);
    }
  }

  async get<T>(url: string, params?: Record<string, any>, config?: Omit<ApiRequestConfig, 'method' | 'body'>): Promise<ApiResponse<T>> {
    // Convert params to query string
    const queryString = params ? '?' + new URLSearchParams(params).toString() : '';
    const fullUrl = url + queryString;
    return this.makeRequest<T>(fullUrl, { ...config, method: 'GET' });
  }

  async post<T>(url: string, body?: any, config?: Omit<ApiRequestConfig, 'method' | 'body'>): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, { ...config, method: 'POST', body });
  }

  async put<T>(url: string, body?: any, config?: Omit<ApiRequestConfig, 'method' | 'body'>): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, { ...config, method: 'PUT', body });
  }

  async delete<T>(url: string, config?: Omit<ApiRequestConfig, 'method' | 'body'>): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, { ...config, method: 'DELETE' });
  }

  async patch<T>(url: string, body?: any, config?: Omit<ApiRequestConfig, 'method' | 'body'>): Promise<ApiResponse<T>> {
    return this.makeRequest<T>(url, { ...config, method: 'PATCH', body });
  }
}

// ================================
// UTILITY FUNCTIONS
// ================================

export function unwrapApiResponse<T>(response: ApiResponse<T>): T {
  return response.data;
}

// ================================
// API CONFIG
// ================================

const API_CONFIG = {
  BASE_URL: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api/v3',
  TIMEOUT: 30000,
};

// ================================
// CLIENT INSTANCES
// ================================

export const apiClient = new ApiClient(API_CONFIG.BASE_URL);
export const quantClient = new ApiClient(API_CONFIG.BASE_URL);
export const kiteApiClient = new ApiClient(process.env.REACT_APP_KITE_API_URL || 'https://api.kite.trade');
export const backendApiClient = new ApiClient(process.env.REACT_APP_BACKEND_URL || 'http://localhost:8000/api/v3');

// ================================
// EXPORTS
// ================================

export { ApiClient };
export type { ApiResponse, ApiRequestConfig };
