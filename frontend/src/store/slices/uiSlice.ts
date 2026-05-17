import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export type Theme = 'light' | 'dark' | 'system';
export type Layout = 'default' | 'compact' | 'professional';
export type PanelSize = 'small' | 'medium' | 'large';

export interface Panel {
  id: string;
  title: string;
  component: string;
  position: { x: number; y: number };
  size: { width: number; height: number };
  isVisible: boolean;
  isMinimized: boolean;
  zIndex: number;
}

export interface Notification {
  id: string;
  type: 'info' | 'success' | 'warning' | 'error';
  title: string;
  message: string;
  timestamp: string;
  isRead: boolean;
  autoClose?: boolean;
  duration?: number;
}

interface UIState {
  theme: Theme;
  layout: Layout;
  sidebar: {
    isOpen: boolean;
    width: number;
  };
  panels: Panel[];
  notifications: Notification[];
  modals: {
    orderEntry: boolean;
    settings: boolean;
    about: boolean;
  };
  loading: {
    global: boolean;
    components: Record<string, boolean>;
  };
  preferences: {
    autoSave: boolean;
    showNotifications: boolean;
    soundEnabled: boolean;
    chartType: 'candlestick' | 'line' | 'area';
    defaultTimeframe: string;
    refreshInterval: number;
  };
  errors: {
    global: string | null;
    components: Record<string, string | null>;
  };
}

const initialState: UIState = {
  theme: 'dark',
  layout: 'professional',
  sidebar: {
    isOpen: true,
    width: 280,
  },
  panels: [
    {
      id: 'market-overview',
      title: 'Market Overview',
      component: 'MarketOverview',
      position: { x: 0, y: 0 },
      size: { width: 400, height: 300 },
      isVisible: true,
      isMinimized: false,
      zIndex: 1,
    },
    {
      id: 'portfolio',
      title: 'Portfolio',
      component: 'Portfolio',
      position: { x: 420, y: 0 },
      size: { width: 400, height: 300 },
      isVisible: true,
      isMinimized: false,
      zIndex: 2,
    },
  ],
  notifications: [],
  modals: {
    orderEntry: false,
    settings: false,
    about: false,
  },
  loading: {
    global: false,
    components: {},
  },
  preferences: {
    autoSave: true,
    showNotifications: true,
    soundEnabled: false,
    chartType: 'candlestick',
    defaultTimeframe: '15minute',
    refreshInterval: 5000,
  },
  errors: {
    global: null,
    components: {},
  },
};

export const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    setTheme: (state, action: PayloadAction<Theme>) => {
      state.theme = action.payload;
    },
    setLayout: (state, action: PayloadAction<Layout>) => {
      state.layout = action.payload;
    },
    toggleSidebar: (state) => {
      state.sidebar.isOpen = !state.sidebar.isOpen;
    },
    setSidebarWidth: (state, action: PayloadAction<number>) => {
      state.sidebar.width = action.payload;
    },
    addPanel: (state, action: PayloadAction<Omit<Panel, 'zIndex'>>) => {
      const maxZIndex = Math.max(...state.panels.map(p => p.zIndex), 0);
      state.panels.push({
        ...action.payload,
        zIndex: maxZIndex + 1,
      });
    },
    removePanel: (state, action: PayloadAction<string>) => {
      state.panels = state.panels.filter(panel => panel.id !== action.payload);
    },
    updatePanel: (state, action: PayloadAction<{ id: string; updates: Partial<Panel> }>) => {
      const { id, updates } = action.payload;
      const panel = state.panels.find(p => p.id === id);
      if (panel) {
        Object.assign(panel, updates);
      }
    },
    bringPanelToFront: (state, action: PayloadAction<string>) => {
      const panel = state.panels.find(p => p.id === action.payload);
      if (panel) {
        const maxZIndex = Math.max(...state.panels.map(p => p.zIndex));
        panel.zIndex = maxZIndex + 1;
      }
    },
    addNotification: (state, action: PayloadAction<Omit<Notification, 'id' | 'timestamp' | 'isRead'>>) => {
      const notification: Notification = {
        ...action.payload,
        id: Date.now().toString(),
        timestamp: new Date().toISOString(),
        isRead: false,
      };
      state.notifications.unshift(notification);
      
      // Keep only last 50 notifications
      if (state.notifications.length > 50) {
        state.notifications = state.notifications.slice(0, 50);
      }
    },
    markNotificationAsRead: (state, action: PayloadAction<string>) => {
      const notification = state.notifications.find(n => n.id === action.payload);
      if (notification) {
        notification.isRead = true;
      }
    },
    removeNotification: (state, action: PayloadAction<string>) => {
      state.notifications = state.notifications.filter(n => n.id !== action.payload);
    },
    clearAllNotifications: (state) => {
      state.notifications = [];
    },
    openModal: (state, action: PayloadAction<keyof UIState['modals']>) => {
      state.modals[action.payload] = true;
    },
    closeModal: (state, action: PayloadAction<keyof UIState['modals']>) => {
      state.modals[action.payload] = false;
    },
    setGlobalLoading: (state, action: PayloadAction<boolean>) => {
      state.loading.global = action.payload;
    },
    setComponentLoading: (state, action: PayloadAction<{ component: string; loading: boolean }>) => {
      const { component, loading } = action.payload;
      state.loading.components[component] = loading;
    },
    updatePreferences: (state, action: PayloadAction<Partial<UIState['preferences']>>) => {
      state.preferences = { ...state.preferences, ...action.payload };
    },
    setGlobalError: (state, action: PayloadAction<string | null>) => {
      state.errors.global = action.payload;
    },
    setComponentError: (state, action: PayloadAction<{ component: string; error: string | null }>) => {
      const { component, error } = action.payload;
      state.errors.components[component] = error;
    },
    clearAllErrors: (state) => {
      state.errors.global = null;
      state.errors.components = {};
    },
  },
});

export const {
  setTheme,
  setLayout,
  toggleSidebar,
  setSidebarWidth,
  addPanel,
  removePanel,
  updatePanel,
  bringPanelToFront,
  addNotification,
  markNotificationAsRead,
  removeNotification,
  clearAllNotifications,
  openModal,
  closeModal,
  setGlobalLoading,
  setComponentLoading,
  updatePreferences,
  setGlobalError,
  setComponentError,
  clearAllErrors,
} = uiSlice.actions;

// Selectors
export const selectUI = (state: { ui: UIState }) => state.ui;
export const selectTheme = (state: { ui: UIState }) => state.ui.theme;
export const selectLayout = (state: { ui: UIState }) => state.ui.layout;
export const selectSidebar = (state: { ui: UIState }) => state.ui.sidebar;
export const selectPanels = (state: { ui: UIState }) => state.ui.panels;
export const selectNotifications = (state: { ui: UIState }) => state.ui.notifications;
export const selectUnreadNotifications = (state: { ui: UIState }) => 
  state.ui.notifications.filter(n => !n.isRead);
export const selectModals = (state: { ui: UIState }) => state.ui.modals;
export const selectLoading = (state: { ui: UIState }) => state.ui.loading;
export const selectPreferences = (state: { ui: UIState }) => state.ui.preferences;
export const selectErrors = (state: { ui: UIState }) => state.ui.errors;

export default uiSlice.reducer;
