import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface User {
  user_id: string;
  user_name: string;
  user_shortname: string;
  email: string;
  user_type: string;
  broker: string;
  exchanges: string[];
  products: string[];
  order_types: string[];
  avatar_url?: string;
}

export interface SessionData {
  user: User;
  access_token: string;
  refresh_token?: string;
  public_token: string;
  login_time: string;
  api_key: string;
}

interface AuthState {
  isAuthenticated: boolean;
  sessionData: SessionData | null;
  loginUrl: string | null;
  isLoading: boolean;
  error: string | null;
}

const initialState: AuthState = {
  isAuthenticated: false,
  sessionData: null,
  loginUrl: null,
  isLoading: false,
  error: null,
};

export const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    setLoginUrl: (state, action: PayloadAction<string>) => {
      state.loginUrl = action.payload;
    },
    setSessionData: (state, action: PayloadAction<SessionData>) => {
      state.sessionData = action.payload;
      state.isAuthenticated = true;
      state.error = null;
    },
    logout: (state) => {
      state.isAuthenticated = false;
      state.sessionData = null;
      state.loginUrl = null;
      state.error = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
});

export const { 
  setLoading, 
  setError, 
  setLoginUrl, 
  setSessionData, 
  logout, 
  clearError 
} = authSlice.actions;

// Selectors
export const selectAuth = (state: { auth: AuthState }) => state.auth;
export const selectIsAuthenticated = (state: { auth: AuthState }) => state.auth.isAuthenticated;
export const selectUser = (state: { auth: AuthState }) => state.auth.sessionData?.user;
export const selectSessionData = (state: { auth: AuthState }) => state.auth.sessionData;
export const selectAuthLoading = (state: { auth: AuthState }) => state.auth.isLoading;
export const selectAuthError = (state: { auth: AuthState }) => state.auth.error;

export default authSlice.reducer;
