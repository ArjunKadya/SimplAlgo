import { configureStore } from '@reduxjs/toolkit';
import { setupListeners } from '@reduxjs/toolkit/query';
import authSlice from './slices/authSlice';
import marketDataSlice from './slices/marketDataSlice';
import portfolioSlice from './slices/portfolioSlice';
import quantSlice from './slices/quantSlice';
import streamingSlice from './slices/streamingSlice';
import uiSlice from './slices/uiSlice';

export const store = configureStore({
  reducer: {
    // Feature slices
    auth: authSlice,
    marketData: marketDataSlice,
    portfolio: portfolioSlice,
    quant: quantSlice,
    streaming: streamingSlice,
    ui: uiSlice,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST', 'persist/REHYDRATE'],
      },
    }),
  devTools: process.env.NODE_ENV !== 'production',
});

// Enable listener behavior for the store
setupListeners(store.dispatch);

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

// Export hooks for type safety
export { useAppDispatch, useAppSelector } from './hooks';
