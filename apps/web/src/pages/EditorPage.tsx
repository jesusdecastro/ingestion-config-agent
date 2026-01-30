import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useWorkspaceStore } from '../stores/workspace';

export function EditorPage() {
  const navigate = useNavigate();
  const { currentSessionId } = useWorkspaceStore();

  useEffect(() => {
    if (!currentSessionId) {
      navigate('/projects');
    }
  }, [currentSessionId, navigate]);

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">Editor</h1>
          <p className="text-gray-600">Select a project to start editing</p>
        </div>
      </div>
    </div>
  );
}
