import { useEditorStore } from '../stores/editor';
import { CodeEditor } from '../components/CodeEditor';
import { ChatPanel } from '../components/ChatPanel';
import { ApprovalBanner } from '../components/ApprovalBanner';
import { CompactMetadataEditor } from '../components/CompactMetadataEditor';
import { ExportMenu } from '../components/ExportMenu';
import { AWSReconnectBanner } from '../components/AWSReconnectBanner';

export function EditorPage() {
  const { format, setFormat, content, setContent, markClean, isDirty } = useEditorStore();

  const handleSave = () => {
    // TODO: Implement save to backend
    markClean();
    console.log('Saved!');
  };

  const handleClear = () => {
    if (confirm('Are you sure you want to clear the editor? This cannot be undone.')) {
      setContent('');
      markClean();
    }
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(content);
      console.log('Copied to clipboard!');
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  const handleValidate = async () => {
    // Validation is automatic in CodeEditor, this button just focuses attention
    console.log('Validation running...');
  };

  return (
    <div className="h-full flex flex-col bg-gray-50 overflow-hidden">
      {/* Header - All editor actions */}
      <div className="bg-white border-b border-gray-200 px-6 py-2 flex-shrink-0">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-red-600 to-red-700 flex items-center justify-center shadow-sm">
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <div>
              <h1 className="text-lg font-bold text-gray-900">ODCS IDE</h1>
              <p className="text-xs text-gray-500">AI-powered DataContract editor</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {/* Content Actions Group */}
            <CompactMetadataEditor />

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

            <button
              type="button"
              onClick={handleCopy}
              className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors font-medium text-sm flex items-center gap-2"
              title="Copy to clipboard"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
              </svg>
              Copy
            </button>

            <button
              type="button"
              onClick={handleClear}
              className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors font-medium text-sm flex items-center gap-2"
              title="Clear editor"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
              Clear
            </button>

            <div className="h-6 w-px bg-gray-300"></div>

            {/* File Actions Group */}
            <button
              type="button"
              onClick={handleValidate}
              className="px-3 py-1.5 bg-blue-50 hover:bg-blue-100 text-blue-700 rounded-lg transition-colors font-medium text-sm flex items-center gap-2"
              title="Validate contract"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Validate
            </button>

            <button
              onClick={handleSave}
              disabled={!isDirty}
              className="px-4 py-1.5 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-all font-medium shadow-sm hover:shadow-md flex items-center gap-2 text-sm"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4" />
              </svg>
              {isDirty ? 'Save' : 'Saved'}
            </button>

            <ExportMenu />
          </div>
        </div>
      </div>

      {/* AWS Reconnect Banner */}
      <AWSReconnectBanner />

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
