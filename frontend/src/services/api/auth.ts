/**
 * Authentication API Module
 * Handles user authentication and session management
 */

import { apiClient, unwrapApiResponse } from './client';
import type {
  AuthResponse,
  UserProfile,
  Session,
  LoginRequest,
  TokenRequest,
} from './types';

// ================================
// AUTHENTICATION ENDPOINTS
// ================================

export class AuthApi {

  /**
   * Initiate login and get request token URL
   */
  async getLoginUrl(): Promise<{ login_url: string }> {
    const response = await apiClient.get<{ login_url: string }>('/login');
    return unwrapApiResponse(response);
  }

  /**
   * Generate session using request token
   */
  async generateSession(request: TokenRequest): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>('/session/token', request);
    return unwrapApiResponse(response);
  }

  /**
   * Login with credentials (if direct login is supported)
   */
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>('/login', credentials);
    const authData = unwrapApiResponse(response);
    
    // Store auth data in localStorage
    if (authData.access_token) {
      localStorage.setItem('kite_access_token', authData.access_token);
      localStorage.setItem('kite_refresh_token', authData.refresh_token || '');
      localStorage.setItem('kite_user_id', authData.user_id);
    }
    
    return authData;
  }

  /**
   * Refresh access token
   */
  async refreshToken(refreshToken: string): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>('/session/refresh', {
      refresh_token: refreshToken,
    });
    
    const authData = unwrapApiResponse(response);
    
    // Update stored tokens
    if (authData.access_token) {
      localStorage.setItem('kite_access_token', authData.access_token);
      if (authData.refresh_token) {
        localStorage.setItem('kite_refresh_token', authData.refresh_token);
      }
    }
    
    return authData;
  }

  /**
   * Logout and invalidate session
   */
  async logout(): Promise<{ success: boolean }> {
    try {
      const response = await apiClient.delete<{ success: boolean }>('/session/token');
      const result = unwrapApiResponse(response);
      
      // Clear stored auth data
      this.clearAuthData();
      
      return result;
    } catch (error) {
      // Even if API call fails, clear local data
      this.clearAuthData();
      return { success: true };
    }
  }

  /**
   * Get current user profile
   */
  async getUserProfile(): Promise<UserProfile> {
    const response = await apiClient.get<UserProfile>('/user/profile');
    return unwrapApiResponse(response);
  }

  /**
   * Get current session details
   */
  async getSessionDetails(): Promise<Session> {
    const response = await apiClient.get<Session>('/user/session');
    return unwrapApiResponse(response);
  }

  /**
   * Validate current session
   */
  async validateSession(): Promise<{ valid: boolean; user_id?: string }> {
    try {
      const profile = await this.getUserProfile();
      return {
        valid: true,
        user_id: profile.user_id,
      };
    } catch (error) {
      return { valid: false };
    }
  }

  /**
   * Check if user is currently authenticated
   */
  isAuthenticated(): boolean {
    const token = localStorage.getItem('kite_access_token');
    return !!token && token.length > 0;
  }

  /**
   * Get stored access token
   */
  getAccessToken(): string | null {
    return localStorage.getItem('kite_access_token');
  }

  /**
   * Get stored refresh token
   */
  getRefreshToken(): string | null {
    return localStorage.getItem('kite_refresh_token');
  }

  /**
   * Get stored user ID
   */
  getUserId(): string | null {
    return localStorage.getItem('kite_user_id');
  }

  /**
   * Clear all stored authentication data
   */
  clearAuthData(): void {
    localStorage.removeItem('kite_access_token');
    localStorage.removeItem('kite_refresh_token');
    localStorage.removeItem('kite_user_id');
    localStorage.removeItem('kite_user_profile');
  }

  /**
   * Store user profile in localStorage
   */
  storeUserProfile(profile: UserProfile): void {
    localStorage.setItem('kite_user_profile', JSON.stringify(profile));
  }

  /**
   * Get stored user profile
   */
  getStoredUserProfile(): UserProfile | null {
    const stored = localStorage.getItem('kite_user_profile');
    if (stored) {
      try {
        return JSON.parse(stored);
      } catch (error) {
        console.error('Error parsing stored user profile:', error);
        return null;
      }
    }
    return null;
  }

  /**
   * Auto-refresh token if needed
   */
  async autoRefreshToken(): Promise<boolean> {
    const refreshToken = this.getRefreshToken();
    if (!refreshToken) {
      return false;
    }

    try {
      await this.refreshToken(refreshToken);
      return true;
    } catch (error) {
      console.error('Auto-refresh failed:', error);
      this.clearAuthData();
      return false;
    }
  }

  /**
   * Initialize authentication state from stored data
   */
  async initializeAuth(): Promise<{
    isAuthenticated: boolean;
    user?: UserProfile;
    needsRefresh?: boolean;
  }> {
    const token = this.getAccessToken();
    
    if (!token) {
      return { isAuthenticated: false };
    }

    try {
      // Try to validate current session
      const validation = await this.validateSession();
      
      if (validation.valid) {
        const profile = await this.getUserProfile();
        this.storeUserProfile(profile);
        
        return {
          isAuthenticated: true,
          user: profile,
        };
      } else {
        // Session invalid, try to refresh
        const refreshSuccess = await this.autoRefreshToken();
        
        if (refreshSuccess) {
          const profile = await this.getUserProfile();
          this.storeUserProfile(profile);
          
          return {
            isAuthenticated: true,
            user: profile,
            needsRefresh: true,
          };
        } else {
          return { isAuthenticated: false };
        }
      }
    } catch (error) {
      console.error('Auth initialization failed:', error);
      return { isAuthenticated: false };
    }
  }
}

// ================================
// UTILITY FUNCTIONS
// ================================

/**
 * Check if access token is expired (basic check)
 */
export function isTokenExpired(token: string): boolean {
  if (!token) return true;
  
  try {
    // If token is JWT, decode and check expiry
    const parts = token.split('.');
    if (parts.length === 3) {
      const payload = JSON.parse(atob(parts[1]));
      const exp = payload.exp;
      if (exp) {
        return Date.now() >= exp * 1000;
      }
    }
  } catch (error) {
    // If not JWT or parsing fails, assume not expired
    console.warn('Could not parse token expiry:', error);
  }
  
  return false;
}

/**
 * Get time until token expires
 */
export function getTokenExpiryTime(token: string): Date | null {
  if (!token) return null;
  
  try {
    const parts = token.split('.');
    if (parts.length === 3) {
      const payload = JSON.parse(atob(parts[1]));
      const exp = payload.exp;
      if (exp) {
        return new Date(exp * 1000);
      }
    }
  } catch (error) {
    console.warn('Could not parse token expiry:', error);
  }
  
  return null;
}

/**
 * Format authentication error messages
 */
export function formatAuthError(error: any): string {
  if (error?.response?.data?.message) {
    return error.response.data.message;
  }
  
  if (error?.message) {
    return error.message;
  }
  
  switch (error?.response?.status) {
    case 401:
      return 'Invalid credentials or session expired';
    case 403:
      return 'Access forbidden';
    case 429:
      return 'Too many login attempts. Please try again later';
    case 500:
      return 'Server error. Please try again later';
    default:
      return 'Authentication failed. Please try again';
  }
}

// ================================
// EXPORTS
// ================================

export const authApi = new AuthApi();
export default authApi;
