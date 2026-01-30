import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useWorkspaceStore } from '../stores/workspace';

export function EditorPage() {
  const navigate = useNavigate();
  const { currentSessionId } = useWorkspaceStore();

  // Removed redirect to /projects - allow working without session

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">ODCS Contract Editor</h1>
          <p className="text-gray-600 mb-8">
            {currentSessionId 
              ? 'Session loaded. Start editing your contract.'
              : 'Ready to create ODCS DataContracts with AI assistance'}
          </p>
          <div className="space-y-4">
            <button
              type="button"
              className="px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
              onClick={() => {/* TODO: Start new contract */}}
            >
              Start New Contract
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
