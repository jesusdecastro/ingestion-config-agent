import { useEditorStore } from '../stores/editor';
import { CodeEditor } from '../components/CodeEditor';
import { ChatPanel } from '../components/ChatPanel';
import { ApprovalBanner } from '../components/ApprovalBanner';
import { ContractMetadataPanel } from '../components/ContractMetadataPanel';
import { ExportMenu } from '../components/ExportMenu';
import { AWSReconnectBanner } from '../components/AWSReconnectBanner';

export function EditorPage() {
  const { format, setFormat, markClean, isDirty } = useEditorStore();

  const handleSave = () => {
    // TODO: Implement save to backend
    markClean();
    console.log('Saved!');
  };

  return (
    <div className="h-full flex flex-col bg-gray-50 overflow-hidden">
      {/* Header - Reduced padding */}
      <div className="bg-white border-b border-gray-200 px-6 py-2 flex-shrink-0">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-red-600 to-red-700 flex items-center justify-center shadow-sm">
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <div>
              <h1 className="text-lg font-bold text-gray-900">DataContract Editor</h1>
              <p className="text-xs text-gray-500">Create and validate ODCS contracts with AI assistance</p>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            {/* Export Menu */}
            <ExportMenu />
            
            {/* Format Selector */}
            <div className="flex items-center gap-2 px-2 py-1.5 bg-gray-100 rounded-lg">
              <svg className="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
              </svg>
              <select
                value={format}
                onChange={(e) => setFormat(e.target.value as 'json' | 'yaml')}
                className="bg-transparent border-none focus:outline-none text-sm font-medium text-gray-700 cursor-pointer"
              >
                <option value="json">JSON</option>
                <option value="yaml">YAML</option>
              </select>
            </div>

            {/* Save Button */}
            <button
              onClick={handleSave}
              disabled={!isDirty}
              className="px-4 py-1.5 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-all font-medium shadow-sm hover:shadow-md flex items-center gap-2 text-sm"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4" />
              </svg>
              {isDirty ? 'Save Changes' : 'Saved'}
            </button>
          </div>
        </div>
      </div>

      {/* AWS Reconnect Banner */}
      <AWSReconnectBanner />

      {/* Contract Metadata Panel */}
      <ContractMetadataPanel />

      {/* Approval Banner */}
      <ApprovalBanner />

      {/* Main Content - Editor and Chat - Maximized space */}
      <div className="flex-1 px-4 pb-4 pt-2 min-h-0 overflow-hidden">
        <div className="h-full grid lg:grid-cols-2 gap-3">
          {/* Editor Panel */}
          <div className="flex flex-col min-h-0 bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
            <div className="flex-1 min-h-0 overflow-hidden">
              <CodeEditor />
            </div>
          </div>

          {/* Chat Panel */}
          <div className="flex flex-col min-h-0 bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
            <ChatPanel />
          </div>
        </div>
      </div>
    </div>
  );
}
