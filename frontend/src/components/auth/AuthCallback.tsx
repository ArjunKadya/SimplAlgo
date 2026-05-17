import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CheckCircle, XCircle, RefreshCw } from 'lucide-react';

const AuthCallback: React.FC = () => {
  const navigate = useNavigate();
  const [status, setStatus] = useState<'processing' | 'success' | 'error'>('processing');
  const [message, setMessage] = useState('Processing authentication...');
  const [requestToken, setRequestToken] = useState<string>('');
  const [countdown, setCountdown] = useState(0);

  useEffect(() => {
    const handleCallback = async () => {
      try {
        console.log('🔄 Starting authentication callback process...');
        
        // Get URL parameters
        const urlParams = new URLSearchParams(window.location.search);
        const token = urlParams.get('request_token');
        const authStatus = urlParams.get('status');

        console.log('📝 URL Parameters:', { token: token?.substring(0, 10) + '...', authStatus });

        if (!token) {
          console.error('❌ No request token found in URL');
          setStatus('error');
          setMessage('No request token received from Zerodha');
          return;
        }

        if (authStatus !== 'success') {
          console.error('❌ Authentication status not success:', authStatus);
          setStatus('error');
          setMessage('Authentication failed or was cancelled');
          return;
        }

        setRequestToken(token);
        setMessage(`Request token received: ${token.substring(0, 10)}...`);

        console.log('🔄 Attempting automatic token exchange...');

        // Try to automatically exchange the token
        const response = await fetch('/api/v3/token/exchange-token', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ request_token: token }),
        });

        console.log('📡 Token exchange response status:', response.status);

        if (response.ok) {
          const data = await response.json();
          console.log('✅ Token exchange response:', { status: data.status, hasData: !!data.data });
          
          if (data.status === 'success') {
            setStatus('success');
            setMessage('Authentication successful! Token exchanged automatically.');
            console.log('🎉 Token exchange successful, redirecting in 3 seconds...');
            
            // Start countdown
            setCountdown(3);
            const countdownInterval = setInterval(() => {
              setCountdown(prev => {
                if (prev <= 1) {
                  clearInterval(countdownInterval);
                  console.log('🔄 Redirecting to dashboard...');
                  navigate('/dashboard?section=token', { replace: true });
                  return 0;
                }
                return prev - 1;
              });
            }, 1000);
          } else {
            throw new Error(data.message || 'Token exchange failed');
          }
        } else {
          const errorText = await response.text();
          console.error('❌ Token exchange HTTP error:', response.status, errorText);
          throw new Error(`HTTP ${response.status}: Token exchange failed`);
        }

      } catch (error) {
        console.error('💥 Callback error:', error);
        setStatus('error');
        setMessage(error instanceof Error ? error.message : 'Unknown error occurred');
      }
    };

    handleCallback();
  }, [navigate]);

  const handleManualRedirect = () => {
    console.log('🔄 Manual redirect triggered...');
    if (requestToken) {
      const url = `/dashboard?section=token&request_token=${requestToken}`;
      console.log('🔗 Redirecting to:', url);
      navigate(url, { replace: true });
    } else {
      const url = '/dashboard?section=token';
      console.log('🔗 Redirecting to:', url);
      navigate(url, { replace: true });
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 flex items-center justify-center p-4">
      <div className="bg-gray-800 rounded-lg p-8 max-w-md w-full">
        <div className="text-center">
          {status === 'processing' && (
            <>
              <RefreshCw className="w-16 h-16 text-blue-500 mx-auto mb-4 animate-spin" />
              <h1 className="text-2xl font-bold text-white mb-2">Processing Authentication</h1>
            </>
          )}
          
          {status === 'success' && (
            <>
              <CheckCircle className="w-16 h-16 text-green-500 mx-auto mb-4" />
              <h1 className="text-2xl font-bold text-white mb-2">Authentication Successful!</h1>
            </>
          )}
          
          {status === 'error' && (
            <>
              <XCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
              <h1 className="text-2xl font-bold text-white mb-2">Authentication Error</h1>
            </>
          )}

          <p className="text-gray-300 mb-6">{message}</p>

          {requestToken && (
            <div className="bg-gray-700 rounded-lg p-4 mb-4">
              <p className="text-sm text-gray-400 mb-2">Request Token:</p>
              <p className="text-xs text-green-400 font-mono break-all">{requestToken}</p>
            </div>
          )}

          <div className="space-y-3">
            {status === 'success' && (
              <div>
                <p className="text-sm text-gray-400 mb-3">
                  {countdown > 0 ? `Redirecting in ${countdown} seconds...` : 'Redirecting to dashboard...'}
                </p>
                <button
                  onClick={handleManualRedirect}
                  className="w-full px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700"
                >
                  Go to Dashboard Now
                </button>
              </div>
            )}
            
            {status === 'error' && (
              <>
                <button
                  onClick={handleManualRedirect}
                  className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
                >
                  Continue to Dashboard
                </button>
                {requestToken && (
                  <p className="text-xs text-gray-400">
                    You can manually enter the request token in the token management page
                  </p>
                )}
              </>
            )}
            
            {status === 'processing' && (
              <div>
                <button
                  onClick={handleManualRedirect}
                  className="w-full px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 mb-2"
                >
                  Skip Auto-Processing
                </button>
                <p className="text-xs text-gray-400">
                  If auto-processing takes too long, click above to continue manually
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AuthCallback;
