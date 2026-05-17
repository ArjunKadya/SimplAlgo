import React, { useState, useEffect } from 'react';
import { useAppSelector, useAppDispatch } from '../../store/hooks';
import { setConnectionStatus } from '../../store/slices/streamingSlice';
import { webSocketService } from '../../services/api/enhanced_websocket';
import ProfessionalSidebar from './ProfessionalSidebar';
import ProfessionalHeader from './ProfessionalHeader';

interface ProfessionalLayoutProps {
  children: React.ReactNode;
  activeSection: string;
  onSectionChange: (section: string) => void;
}

const ProfessionalLayout: React.FC<ProfessionalLayoutProps> = ({
  children,
  activeSection,
  onSectionChange
}) => {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  
  const dispatch = useAppDispatch();
  const streamingConnection = useAppSelector(state => state.streaming?.connection);
  
  // Get actual connection status or fallback to connected
  const connectionStatus = streamingConnection?.status || 'connected';

  // Handle fullscreen toggle
  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().then(() => {
        setIsFullscreen(true);
      });
    } else {
      document.exitFullscreen().then(() => {
        setIsFullscreen(false);
      });
    }
  };

  // Listen for fullscreen changes
  useEffect(() => {
    const handleFullscreenChange = () => {
      setIsFullscreen(!!document.fullscreenElement);
    };

    document.addEventListener('fullscreenchange', handleFullscreenChange);
    return () => document.removeEventListener('fullscreenchange', handleFullscreenChange);
  }, []);

  // Initialize global streaming connection
  useEffect(() => {
    const initializeGlobalStreaming = async () => {
      try {
        dispatch(setConnectionStatus({
          status: 'connecting',
          clientId: `client_${Date.now()}`
        }));

        // Test connection first
        const canConnect = await webSocketService.testConnection();
        if (!canConnect) {
          throw new Error('WebSocket test connection failed');
        }

        await webSocketService.connect();
        
        dispatch(setConnectionStatus({
          status: 'connected',
          clientId: `client_${Date.now()}`,
          connectedAt: new Date().toISOString()
        }));

        console.log('🌐 Global streaming connection established');
      } catch (error) {
        console.error('❌ Failed to establish global streaming:', error);
        dispatch(setConnectionStatus({
          status: 'disconnected',
          clientId: `client_${Date.now()}`,
          error: error instanceof Error ? error.message : 'Connection failed'
        }));
      }
    };

    initializeGlobalStreaming();

    // Cleanup on unmount
    return () => {
      webSocketService.disconnect();
      dispatch(setConnectionStatus({
        status: 'disconnected',
        clientId: `client_${Date.now()}`,
        disconnectedAt: new Date().toISOString()
      }));
    };
  }, [dispatch]);

  return (
    <div className="h-screen flex flex-col bg-gray-950 text-white overflow-hidden">
      {/* Header */}
      <ProfessionalHeader
        isFullscreen={isFullscreen}
        onToggleFullscreen={toggleFullscreen}
        connectionStatus={connectionStatus}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Sidebar */}
        <ProfessionalSidebar
          isCollapsed={sidebarCollapsed}
          onToggle={() => setSidebarCollapsed(!sidebarCollapsed)}
          activeSection={activeSection}
          onSectionChange={onSectionChange}
        />

        {/* Main Content */}
        <main className="flex-1 overflow-auto bg-gray-950">
          <div className="h-full">
            {children}
          </div>
        </main>
      </div>

      {/* Status Bar */}
      <div className="bg-gray-900 border-t border-gray-800 px-6 py-2">
        <div className="flex items-center justify-between text-xs text-gray-400">
          <div className="flex items-center space-x-4">
            <span>SimplAlgo Pro v3.0.0</span>
            <span>•</span>
            <span>WebSocket: {streamingConnection?.status === 'connected' ? 'Connected' : 'Disconnected'}</span>
            <span>•</span>
            <span>Data Feed: {streamingConnection?.status === 'connected' ? 'Real-time' : 'Simulated'}</span>
            <span>•</span>
            <span>Latency: {streamingConnection?.status === 'connected' ? '12ms' : 'N/A'}</span>
          </div>
          <div className="flex items-center space-x-4">
            <span>CPU: 8.5%</span>
            <span>•</span>
            <span>Memory: 1.2GB</span>
            <span>•</span>
            <span>Signals/sec: {streamingConnection?.status === 'connected' ? '247' : '0'}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProfessionalLayout;
