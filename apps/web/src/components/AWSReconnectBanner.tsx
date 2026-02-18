import { useEffect, useState } from 'react';

interface AWSReconnectBannerProps {
  onReconnectSuccess?: () => void;
}

export function AWSReconnectBanner({ onReconnectSuccess }: AWSReconnectBannerProps) {
  const [hasCredentialIssue, setHasCredentialIssue] = useState(false);
  const [showBanner, setShowBanner] = useState(false);
  const [isReconnecting, setIsReconnecting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const checkAWSStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/aws/status');
      const data = await response.json();

      if (!data.valid) {
        setHasCredentialIssue(true);
        setShowBanner(true);
        setError(data.error || 'AWS credentials are invalid');
      } else {
        setHasCredentialIssue(false);
        setShowBanner(false);
        setError(null);
      }
    } catch (err) {
      console.error('Failed to check AWS status:', err);
    }
  };

  // Check AWS status on mount and periodically
  useEffect(() => {
    checkAWSStatus();

    // Check every 5 minutes
    const interval = setInterval(checkAWSStatus, 5 * 60 * 1000);
    return () => clearInterval(interval);
  }, [checkAWSStatus]);

  const handleReconnect = async () => {
    setIsReconnecting(true);
    setError(null);
    setSuccessMessage(null);

    try {
      // Show instruction to user
      setError('Opening AWS SSO login in your browser. Please complete authentication...');

      const response = await fetch('http://localhost:8000/api/aws/reconnect', {
        method: 'POST',
      });

      const data = await response.json();

      if (data.success) {
        setSuccessMessage(data.message);
        setHasCredentialIssue(false);
        setShowBanner(false);
        setError(null);

        // Call success callback if provided
        if (onReconnectSuccess) {
          onReconnectSuccess();
        }

        // Verify credentials are actually working by checking status again
        setTimeout(async () => {
          await checkAWSStatus();
          setSuccessMessage(null);
        }, 5000);
      } else {
        setError(data.message || 'Failed to reconnect. Please try again.');
      }
    } catch (err) {
      setError('Failed to reconnect to AWS. Please check your AWS CLI configuration.');
      console.error('Reconnection error:', err);
    } finally {
      setIsReconnecting(false);
    }
  };

  const handleDismiss = () => {
    setShowBanner(false);
    // Keep hasCredentialIssue true so bubble shows
  };

  const handleOpenBanner = () => {
    setShowBanner(true);
  };

  // Show success message
  if (successMessage && !hasCredentialIssue) {
    return (
      <div className="bg-green-50 border-b-2 border-green-500 px-6 py-3 flex-shrink-0">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 flex-1">
            <div className="w-10 h-10 rounded-full bg-green-600 flex items-center justify-center">
              <svg
                className="w-6 h-6 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                aria-label="Success icon"
              >
                <title>Success</title>
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M5 13l4 4L19 7"
                />
              </svg>
            </div>
            <div className="flex-1">
              <h3 className="text-sm font-bold text-green-900">AWS Reconnected Successfully</h3>
              <p className="text-xs text-green-700">{successMessage}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setSuccessMessage(null)}
            className="text-green-600 hover:text-green-800"
            aria-label="Close success message"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <title>Close</title>
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
        </div>
      </div>
    );
  }

  // Show alert bubble when banner is closed but issue persists
  if (hasCredentialIssue && !showBanner) {
    return (
      <div className="fixed bottom-6 right-6 z-50 animate-bounce">
        <button
          type="button"
          onClick={handleOpenBanner}
          className="relative w-14 h-14 bg-red-600 rounded-full shadow-2xl hover:bg-red-700 transition-all flex items-center justify-center group"
          title="AWS credentials expired - Click to reconnect"
          aria-label="AWS credentials expired - Click to reconnect"
        >
          {/* Pulsing ring */}
          <span className="absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75 animate-ping"></span>

          {/* Icon */}
          <svg
            className="relative w-7 h-7 text-white"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            aria-label="Warning icon"
          >
            <title>AWS Credentials Expired</title>
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
            />
          </svg>

          {/* Tooltip */}
          <div className="absolute bottom-full mb-2 hidden group-hover:block">
            <div className="bg-gray-900 text-white text-xs rounded py-1 px-2 whitespace-nowrap">
              AWS credentials expired
              <div className="absolute top-full left-1/2 -translate-x-1/2 border-4 border-transparent border-t-gray-900"></div>
            </div>
          </div>
        </button>
      </div>
    );
  }

  // Show full banner
  if (!showBanner) {
    return null;
  }

  return (
    <div className="bg-gradient-to-r from-orange-50 to-red-50 border-b-2 border-red-500 px-6 py-3 flex-shrink-0">
      <div className="flex items-center justify-between gap-4">
        {/* Warning Icon and Message */}
        <div className="flex items-center gap-3 flex-1 min-w-0">
          <div className="flex-shrink-0 w-10 h-10 rounded-full bg-red-600 flex items-center justify-center animate-pulse">
            <svg
              className="w-6 h-6 text-white"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-label="Warning icon"
            >
              <title>AWS Credentials Expired</title>
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
              />
            </svg>
          </div>
          <div className="flex-1 min-w-0">
            <h3 className="text-sm font-bold text-red-900">
              {isReconnecting ? 'Reconnecting to AWS...' : 'AWS Credentials Expired'}
            </h3>
            <p className="text-xs text-red-700">
              {isReconnecting
                ? error ||
                  'Opening AWS SSO login in your browser. Please complete authentication...'
                : error ||
                  'Your AWS session has expired. Click "Reconnect" to open AWS SSO login in your browser.'}
            </p>
          </div>
        </div>

        {/* Reconnect Button */}
        <button
          type="button"
          onClick={handleReconnect}
          disabled={isReconnecting}
          className="flex-shrink-0 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-all font-semibold text-sm shadow-sm hover:shadow-md flex items-center gap-2"
          aria-label={isReconnecting ? 'Reconnecting to AWS' : 'Reconnect to AWS'}
        >
          {isReconnecting ? (
            <>
              <svg
                className="w-5 h-5 animate-spin"
                fill="none"
                viewBox="0 0 24 24"
                aria-label="Loading"
              >
                <title>Loading</title>
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
              Complete login in browser...
            </>
          ) : (
            <>
              <svg
                className="w-5 h-5"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                aria-label="Reconnect icon"
              >
                <title>Reconnect</title>
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                />
              </svg>
              Reconnect AWS
            </>
          )}
        </button>

        {/* Dismiss Button */}
        <button
          type="button"
          onClick={handleDismiss}
          className="flex-shrink-0 text-red-600 hover:text-red-800 transition-colors"
          title="Dismiss (you can reopen from the alert bubble)"
          aria-label="Dismiss AWS reconnect banner"
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <title>Close</title>
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M6 18L18 6M6 6l12 12"
            />
          </svg>
        </button>
      </div>
    </div>
  );
}

// Hook to detect AWS errors and show banner
export function useAWSErrorDetection() {
  const [showReconnectBanner, setShowReconnectBanner] = useState(false);

  const handleAWSError = (error: any) => {
    if (error?.response?.status === 401) {
      const detail = error.response.data?.detail;
      if (detail === 'AWS_CREDENTIALS_EXPIRED' || detail === 'AWS_CREDENTIALS_INVALID') {
        setShowReconnectBanner(true);
      }
    }
  };

  const hideReconnectBanner = () => {
    setShowReconnectBanner(false);
  };

  return {
    showReconnectBanner,
    handleAWSError,
    hideReconnectBanner,
  };
}
