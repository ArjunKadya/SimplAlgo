import React from 'react';
import { CheckCircle, AlertCircle, Activity, Clock } from 'lucide-react';
import { useTokenManager } from './useTokenManager';

interface TokenStatusProps {
  showDetails?: boolean;
  className?: string;
}

export const TokenStatus: React.FC<TokenStatusProps> = ({ 
  showDetails = false, 
  className = '' 
}) => {
  const { tokenStatus, isLoading } = useTokenManager();

  const getStatusColor = () => {
    if (isLoading) return 'text-yellow-500';
    switch (tokenStatus.status) {
      case 'valid': return 'text-green-500';
      case 'expired': return 'text-red-500';
      case 'invalid': return 'text-red-500';
      default: return 'text-gray-500';
    }
  };

  const getStatusIcon = () => {
    if (isLoading) return <Activity size={16} className="animate-pulse" />;
    switch (tokenStatus.status) {
      case 'valid': return <CheckCircle size={16} />;
      case 'expired': return <AlertCircle size={16} />;
      case 'invalid': return <AlertCircle size={16} />;
      default: return <Clock size={16} />;
    }
  };

  const getStatusText = () => {
    if (isLoading) return 'Checking...';
    switch (tokenStatus.status) {
      case 'valid': return 'Valid';
      case 'expired': return 'Expired';
      case 'invalid': return 'Invalid';
      case 'unknown': return 'Unknown';
      default: return 'Unknown';
    }
  };

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      <div className={getStatusColor()}>
        {getStatusIcon()}
      </div>
      <span className={`text-sm ${getStatusColor()}`}>
        {getStatusText()}
      </span>
      {showDetails && tokenStatus.lastChecked && (
        <span className="text-xs text-gray-400">
          ({tokenStatus.lastChecked.toLocaleTimeString()})
        </span>
      )}
    </div>
  );
};
