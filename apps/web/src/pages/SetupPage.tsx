import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useWorkspaceStore } from '../stores/workspace';

export function SetupPage() {
  const navigate = useNavigate();
  const { config, setBasePath, setSessionsPath, setExportsPath, completeSetup } =
    useWorkspaceStore();

  const [basePath, setBasePathLocal] = useState(config.basePath);
  const [sessionsPath, setSessionsPathLocal] = useState(config.sessionsPath);
  const [exportsPath, setExportsPathLocal] = useState(config.exportsPath);
  const [useCustomPaths, setUseCustomPaths] = useState(false);

  useEffect(() => {
    // Auto-populate sessions and exports paths when base path changes
    if (basePath && !useCustomPaths) {
      setSessionsPathLocal(`${basePath}/sessions`);
      setExportsPathLocal(`${basePath}/exports`);
    }
  }, [basePath, useCustomPaths]);

  const handleSave = () => {
    if (!basePath) {
      alert('Please specify a base path');
      return;
    }

    setBasePath(basePath);
    if (useCustomPaths) {
      setSessionsPath(sessionsPath);
      setExportsPath(exportsPath);
    }
    completeSetup();
    navigate('/projects');
  };

  const handleBrowseBasePath = async () => {
    try {
      // Check if File System Access API is available
      if ('showDirectoryPicker' in window) {
        // @ts-expect-error - File System Access API
        const dirHandle = await window.showDirectoryPicker({
          mode: 'readwrite',
        });
        setBasePathLocal(dirHandle.name);
      } else {
        // Fallback to prompt
        const path = prompt('Enter base path:', basePath);
        if (path) {
          setBasePathLocal(path);
        }
      }
    } catch (err) {
      // User cancelled or error occurred
      console.log('Directory selection cancelled or failed:', err);
    }
  };

  const handleBrowseSessionsPath = async () => {
    try {
      if ('showDirectoryPicker' in window) {
        // @ts-expect-error
        const dirHandle = await window.showDirectoryPicker({
          mode: 'readwrite',
        });
        setSessionsPathLocal(dirHandle.name);
      } else {
        const path = prompt('Enter sessions path:', sessionsPath);
        if (path) {
          setSessionsPathLocal(path);
        }
      }
    } catch (err) {
      console.log('Directory selection cancelled or failed:', err);
    }
  };

  const handleBrowseExportsPath = async () => {
    try {
      if ('showDirectoryPicker' in window) {
        // @ts-expect-error
        const dirHandle = await window.showDirectoryPicker({
          mode: 'readwrite',
        });
        setExportsPathLocal(dirHandle.name);
      } else {
        const path = prompt('Enter exports path:', exportsPath);
        if (path) {
          setExportsPathLocal(path);
        }
      }
    } catch (err) {
      console.log('Directory selection cancelled or failed:', err);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-red-50 flex items-center justify-center p-6">
      <div className="max-w-2xl w-full">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="w-20 h-20 bg-red-600 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg">
            <svg
              className="w-10 h-10 text-white"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"
              />
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
              />
            </svg>
          </div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Workspace Setup</h1>
          <p className="text-gray-600">
            Configure where your ODCS projects and exports will be stored
          </p>
        </div>

        {/* Setup Card */}
        <div className="bg-white rounded-2xl shadow-xl p-8 space-y-6">
          {/* Base Path */}
          <div>
            <label className="block text-sm font-semibold text-gray-900 mb-2">Base Directory</label>
            <p className="text-xs text-gray-600 mb-3">
              Main folder where all ODCS data will be stored
            </p>
            <div className="flex gap-2">
              <input
                type="text"
                value={basePath}
                onChange={(e) => setBasePathLocal(e.target.value)}
                placeholder="e.g., C:/Users/YourName/ODCS"
                className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm"
              />
              <button
                type="button"
                onClick={handleBrowseBasePath}
                className="px-4 py-3 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors flex items-center gap-2 text-sm font-medium"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"
                  />
                </svg>
                Browse
              </button>
            </div>
          </div>

          {/* Custom Paths Toggle */}
          <div className="flex items-center gap-3 p-4 bg-gray-50 rounded-lg">
            <input
              type="checkbox"
              id="customPaths"
              checked={useCustomPaths}
              onChange={(e) => setUseCustomPaths(e.target.checked)}
              className="w-4 h-4 text-red-600 border-gray-300 rounded focus:ring-red-500"
            />
            <label
              htmlFor="customPaths"
              className="text-sm font-medium text-gray-900 cursor-pointer"
            >
              Use custom paths for sessions and exports
            </label>
          </div>

          {/* Sessions Path */}
          <div className={useCustomPaths ? '' : 'opacity-50 pointer-events-none'}>
            <label className="block text-sm font-semibold text-gray-900 mb-2">
              Sessions Directory
            </label>
            <p className="text-xs text-gray-600 mb-3">Where project sessions will be saved</p>
            <div className="flex gap-2">
              <input
                type="text"
                value={sessionsPath}
                onChange={(e) => setSessionsPathLocal(e.target.value)}
                disabled={!useCustomPaths}
                className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm disabled:bg-gray-100"
              />
              <button
                type="button"
                onClick={handleBrowseSessionsPath}
                disabled={!useCustomPaths}
                className="px-4 py-3 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors flex items-center gap-2 text-sm font-medium disabled:opacity-50"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"
                  />
                </svg>
                Browse
              </button>
            </div>
          </div>

          {/* Exports Path */}
          <div className={useCustomPaths ? '' : 'opacity-50 pointer-events-none'}>
            <label className="block text-sm font-semibold text-gray-900 mb-2">
              Exports Directory
            </label>
            <p className="text-xs text-gray-600 mb-3">Where exported contracts will be saved</p>
            <div className="flex gap-2">
              <input
                type="text"
                value={exportsPath}
                onChange={(e) => setExportsPathLocal(e.target.value)}
                disabled={!useCustomPaths}
                className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm disabled:bg-gray-100"
              />
              <button
                type="button"
                onClick={handleBrowseExportsPath}
                disabled={!useCustomPaths}
                className="px-4 py-3 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors flex items-center gap-2 text-sm font-medium disabled:opacity-50"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"
                  />
                </svg>
                Browse
              </button>
            </div>
          </div>

          {/* Info Box */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 flex gap-3">
            <svg
              className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
            <div className="text-sm text-blue-900">
              <p className="font-semibold mb-1">Note:</p>
              <p>
                These directories will be created automatically if they don't exist. You can change
                these settings later from the workspace menu.
              </p>
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-3 pt-4">
            <button
              type="button"
              onClick={() => navigate('/')}
              className="flex-1 px-6 py-3 border-2 border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors font-semibold"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={handleSave}
              disabled={!basePath}
              className="flex-1 px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors font-semibold shadow-sm hover:shadow-md"
            >
              Save Configuration
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
