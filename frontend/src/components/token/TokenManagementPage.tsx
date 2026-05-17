import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Key, RefreshCw, Activity, Settings, AlertCircle } from 'lucide-react';
import { TokenStatus } from './TokenStatus';
import { useTokenManager } from './useTokenManager';

export const TokenManagementPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const { 
    isLoading, 
    validateToken, 
    refreshToken, 
    startMonitoring, 
    stopMonitoring, 
    isMonitoring,
    getLoginUrl,
    exchangeToken
  } = useTokenManager();
  
  const [newToken, setNewToken] = useState('');
  const [requestToken, setRequestToken] = useState('');
  const [showTokenInput, setShowTokenInput] = useState(false);
  const [showRequestTokenInput, setShowRequestTokenInput] = useState(false);
  const [actionFeedback, setActionFeedback] = useState<string | null>(null);
  const [loginInfo, setLoginInfo] = useState<{loginUrl: string; apiKey: string; instructions: string[]} | null>(null);

  // Check for request token in URL parameters
  useEffect(() => {
    const urlRequestToken = searchParams.get('request_token');
    if (urlRequestToken) {
      console.log('🎯 Found request token in URL:', urlRequestToken.substring(0, 10) + '...');
      setRequestToken(urlRequestToken);
      setShowRequestTokenInput(true);
      setActionFeedback('Request token loaded from URL - ready to exchange!');
      
      // Clear the feedback after a few seconds
      setTimeout(() => setActionFeedback(null), 5000);
    }
  }, [searchParams]);

  const handleCheckStatus = async () => {
    setActionFeedback('Checking token status...');
    try {
      await validateToken();
      setActionFeedback('Token status checked successfully!');
      setTimeout(() => setActionFeedback(null), 3000);
    } catch (err) {
      setActionFeedback('Failed to check token status');
      setTimeout(() => setActionFeedback(null), 3000);
    }
  };

  const handleRefreshToken = async () => {
    if (!newToken.trim()) {
      setShowTokenInput(true);
      return;
    }
    
    setActionFeedback('Refreshing token...');
    try {
      const success = await refreshToken(newToken);
      if (success) {
        setActionFeedback('Token refreshed successfully!');
        setNewToken('');
        setShowTokenInput(false);
      } else {
        setActionFeedback('Token refresh failed - please check the token');
      }
      setTimeout(() => setActionFeedback(null), 3000);
    } catch (err) {
      setActionFeedback('Failed to refresh token');
      setTimeout(() => setActionFeedback(null), 3000);
    }
  };

  const handleToggleMonitoring = async () => {
    setActionFeedback(isMonitoring ? 'Stopping monitoring...' : 'Starting monitoring...');
    try {
      if (isMonitoring) {
        await stopMonitoring();
        setActionFeedback('Monitoring stopped');
      } else {
        await startMonitoring();
        setActionFeedback('Monitoring started');
      }
      setTimeout(() => setActionFeedback(null), 3000);
    } catch (err) {
      setActionFeedback('Failed to toggle monitoring');
      setTimeout(() => setActionFeedback(null), 3000);
    }
  };

  const handleRecovery = async () => {
    setActionFeedback('Getting login URL...');
    try {
      const info = await getLoginUrl();
      if (info) {
        setLoginInfo(info);
        // Open the auto-generated login URL
        window.open(info.loginUrl, '_blank');
        setShowRequestTokenInput(true);
        setActionFeedback('Login page opened! After login, copy the request token from the URL and enter it below.');
        setTimeout(() => setActionFeedback(null), 10000);
      } else {
        setActionFeedback('Failed to get login URL - check API configuration');
        setTimeout(() => setActionFeedback(null), 5000);
      }
    } catch (err) {
      setActionFeedback('Failed to generate login URL');
      setTimeout(() => setActionFeedback(null), 5000);
    }
  };

  const handleExchangeToken = async () => {
    if (!requestToken.trim()) {
      setActionFeedback('Please enter the request token');
      setTimeout(() => setActionFeedback(null), 3000);
      return;
    }
    
    setActionFeedback('Exchanging request token for access token...');
    try {
      const success = await exchangeToken(requestToken);
      if (success) {
        setActionFeedback('Token exchanged successfully! You are now authenticated.');
        setRequestToken('');
        setShowRequestTokenInput(false);
        setLoginInfo(null);
      } else {
        setActionFeedback('Token exchange failed - please check the request token');
      }
      setTimeout(() => setActionFeedback(null), 5000);
    } catch (err) {
      setActionFeedback('Failed to exchange token');
      setTimeout(() => setActionFeedback(null), 3000);
    }
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <Key className="w-8 h-8 text-blue-500" />
          <div>
            <h1 className="text-2xl font-bold text-white">Token Management</h1>
            <p className="text-gray-400">Zerodha Kite authentication and monitoring</p>
          </div>
        </div>
        
        {/* Current Status */}
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="text-sm text-gray-400 mb-1">Current Status</div>
          <TokenStatus showDetails className="text-lg" />
        </div>
      </div>

      {/* Action Feedback */}
      {actionFeedback && (
        <div className="bg-blue-900 border border-blue-700 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <AlertCircle size={16} className="text-blue-400" />
            <span className="text-blue-100">{actionFeedback}</span>
          </div>
        </div>
      )}

      {/* Token Input (when needed) */}
      {showTokenInput && (
        <div className="bg-gray-800 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-white mb-4">Enter New Access Token</h3>
          
          {/* Instructions for getting token */}
          <div className="bg-blue-900 border border-blue-700 rounded-lg p-4 mb-4">
            <h4 className="font-semibold text-blue-100 mb-2">Manual Token Entry (Alternative Method)</h4>
            <div className="text-sm text-blue-200 mb-3">
              <strong>Recommended:</strong> Use the "Auto Login" button for automatic authentication.
              <br />
              <strong>Manual Option:</strong> If you already have an access token, enter it below.
            </div>
            <ol className="list-decimal list-inside space-y-2 text-sm text-blue-200">
              <li>For manual process, visit: 
                <a 
                  href="https://developers.kite.trade/" 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="ml-2 text-blue-400 hover:text-blue-300 underline"
                >
                  https://developers.kite.trade/
                </a>
              </li>
              <li>Create a Kite Connect app and note your API Key and Secret</li>
              <li>Use authentication URL: kite.trade/connect/login?api_key=YOUR_KEY&v=3</li>
              <li>After login, exchange request token for access token</li>
              <li>Enter the final 32-character access token below</li>
            </ol>
            <div className="mt-3 text-xs text-blue-300">
              Note: The "Auto Login" button handles this entire process automatically using pre-configured API credentials.
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Access Token
              </label>
              <input
                type="text"
                value={newToken}
                onChange={(e) => setNewToken(e.target.value)}
                placeholder="Enter your new Zerodha Kite access token"
                className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div className="flex space-x-3">
              <button
                onClick={handleRefreshToken}
                disabled={!newToken.trim() || isLoading}
                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Update Token
              </button>
              <button
                onClick={() => setShowTokenInput(false)}
                className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Request Token Input (for automatic token exchange) */}
      {showRequestTokenInput && loginInfo && (
        <div className="bg-gray-800 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-white mb-4">Exchange Request Token</h3>
          
          {/* Show instructions */}
          <div className="bg-green-900 border border-green-700 rounded-lg p-4 mb-4">
            <h4 className="font-semibold text-green-100 mb-2">Auto-Generated Login URL Opened</h4>
            <div className="space-y-2 text-sm text-green-200">
              <div>
                <span className="font-medium">API Key:</span> {loginInfo.apiKey}
              </div>
              <div>
                <span className="font-medium">Login URL:</span>
                <br />
                <a 
                  href={loginInfo.loginUrl} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="text-green-400 hover:text-green-300 underline break-all"
                >
                  {loginInfo.loginUrl}
                </a>
              </div>
              <div className="mt-3">
                <span className="font-medium">Next Steps:</span>
                <ol className="list-decimal list-inside mt-1 space-y-1">
                  {loginInfo.instructions.map((instruction, index) => (
                    <li key={index}>{instruction}</li>
                  ))}
                </ol>
              </div>
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Request Token (from redirect URL)
              </label>
              <input
                type="text"
                value={requestToken}
                onChange={(e) => setRequestToken(e.target.value)}
                placeholder="Enter the request token from the URL after login"
                className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div className="flex space-x-3">
              <button
                onClick={handleExchangeToken}
                disabled={!requestToken.trim() || isLoading}
                className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Exchange Token
              </button>
              <button
                onClick={() => {
                  setShowRequestTokenInput(false);
                  setLoginInfo(null);
                  setRequestToken('');
                }}
                className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <button 
          onClick={handleCheckStatus}
          disabled={isLoading}
          className="bg-gray-800 rounded-lg p-4 hover:bg-gray-750 transition-colors cursor-pointer disabled:opacity-50 text-left"
        >
          <div className="flex items-center space-x-3">
            <Activity className="w-6 h-6 text-green-500" />
            <div>
              <div className="font-semibold text-white">Check Status</div>
              <div className="text-sm text-gray-400">Validate current token</div>
            </div>
          </div>
        </button>

        <button 
          onClick={handleRefreshToken}
          disabled={isLoading}
          className="bg-gray-800 rounded-lg p-4 hover:bg-gray-750 transition-colors cursor-pointer disabled:opacity-50 text-left"
        >
          <div className="flex items-center space-x-3">
            <RefreshCw className="w-6 h-6 text-blue-500" />
            <div>
              <div className="font-semibold text-white">Refresh Token</div>
              <div className="text-sm text-gray-400">Get new access token</div>
            </div>
          </div>
        </button>

        <button 
          onClick={handleToggleMonitoring}
          disabled={isLoading}
          className="bg-gray-800 rounded-lg p-4 hover:bg-gray-750 transition-colors cursor-pointer disabled:opacity-50 text-left"
        >
          <div className="flex items-center space-x-3">
            <Settings className={`w-6 h-6 ${isMonitoring ? 'text-green-500' : 'text-purple-500'}`} />
            <div>
              <div className="font-semibold text-white">
                {isMonitoring ? 'Stop Monitor' : 'Auto Monitor'}
              </div>
              <div className="text-sm text-gray-400">
                {isMonitoring ? 'Disable monitoring' : 'Enable monitoring'}
              </div>
            </div>
          </div>
        </button>

        <button 
          onClick={handleRecovery}
          className="bg-gray-800 rounded-lg p-4 hover:bg-gray-750 transition-colors cursor-pointer text-left"
        >
          <div className="flex items-center space-x-3">
            <Settings className="w-6 h-6 text-orange-500" />
            <div>
              <div className="font-semibold text-white">Auto Login</div>
              <div className="text-sm text-gray-400">Get authenticated automatically</div>
            </div>
          </div>
        </button>
      </div>

      {/* Main Dashboard */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-white mb-4">Token Operations</h3>
        <div className="space-y-4">
          <div className="text-gray-300">
            Use the quick actions above to manage your Zerodha Kite authentication token.
          </div>
          <div className="text-sm text-gray-400">
            The system automatically monitors token validity and will alert you when renewal is needed.
          </div>
        </div>
      </div>
      
      {/* Info Section */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-white mb-4">About Token Management</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h4 className="font-semibold text-white mb-2">Enhanced Features</h4>
            <ul className="space-y-1 text-sm text-gray-300">
              <li>• Automatic token expiry detection</li>
              <li>• Real-time validation monitoring</li>
              <li>• Proactive expiry notifications</li>
              <li>• Seamless offline mode fallback</li>
              <li>• One-click token refresh</li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold text-white mb-2">API Setup Guide</h4>
            <div className="space-y-2 text-sm text-gray-300">
              <div>
                <span className="font-medium text-blue-400">1. Developer Console:</span>
                <br />
                <a 
                  href="https://developers.kite.trade/" 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="text-blue-400 hover:text-blue-300 underline break-all"
                >
                  https://developers.kite.trade/
                </a>
              </div>
              <div>
                <span className="font-medium text-green-400">2. Create App:</span>
                <br />
                Get your API Key and Secret
              </div>
              <div>
                <span className="font-medium text-orange-400">3. Auth URL:</span>
                <br />
                kite.trade/connect/login?api_key=YOUR_KEY&v=3
              </div>
            </div>
          </div>
        </div>
        
        <div className="mt-6 p-4 bg-yellow-900/20 border border-yellow-700 rounded-lg">
          <div className="flex items-start space-x-3">
            <AlertCircle className="w-5 h-5 text-yellow-400 mt-0.5" />
            <div>
              <div className="font-semibold text-yellow-100">Important Notes:</div>
              <ul className="mt-2 space-y-1 text-sm text-yellow-200">
                <li>• Tokens expire every day and need daily renewal</li>
                <li>• Always logout from other Kite sessions before getting new token</li>
                <li>• Keep your token secure and don't share it</li>
                <li>• Use the "Get New Token" button for quick access to Kite login</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
