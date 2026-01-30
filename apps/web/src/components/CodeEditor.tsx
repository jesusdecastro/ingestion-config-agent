import Editor from '@monaco-editor/react';
import { useEffect, useState } from 'react';
import { agentAPI } from '../lib/api';
import { useEditorStore } from '../stores/editor';

interface ValidationError {
  field: string;
  message: string;
}

export function CodeEditor() {
  const { content, format, setContent, isDirty } = useEditorStore();
  const [validationErrors, setValidationErrors] = useState<ValidationError[]>([]);
  const [isValidating, setIsValidating] = useState(false);
  const [lastValidated, setLastValidated] = useState<string>('');

  // Auto-validate on content change (debounced)
  useEffect(() => {
    // Skip if content hasn't changed or is empty
    if (!content || content === lastValidated) {
      return;
    }

    // Debounce validation (wait 1 second after user stops typing)
    const timer = setTimeout(async () => {
      setIsValidating(true);
      try {
        const result = await agentAPI.validate(content, format);

        if (result.valid) {
          setValidationErrors([]);
        } else {
          // Parse errors from backend
          const errors =
            result.errors?.map((err: string) => {
              // Parse "field: message" format
              const match = err.match(/^([^:]+):\s*(.+)$/);
              if (match) {
                return { field: match[1], message: match[2] };
              }
              return { field: 'general', message: err };
            }) || [];
          setValidationErrors(errors);
        }

        setLastValidated(content);
      } catch (error) {
        console.error('Validation error:', error);
        // Don't show errors if validation endpoint fails
        setValidationErrors([]);
      } finally {
        setIsValidating(false);
      }
    }, 1000);

    return () => clearTimeout(timer);
  }, [content, format, lastValidated]);

  return (
    <div className="flex flex-col h-full">
      {/* Validation Status Bar */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-gray-200 bg-gray-50 flex-shrink-0">
        <div className="flex items-center gap-2">
          {isValidating ? (
            <>
              <div className="w-2 h-2 rounded-full bg-yellow-500 animate-pulse"></div>
              <span className="text-xs font-medium text-gray-600">Validating...</span>
            </>
          ) : validationErrors.length > 0 ? (
            <>
              <div className="w-2 h-2 rounded-full bg-red-500"></div>
              <span className="text-xs font-medium text-red-600">
                {validationErrors.length} error{validationErrors.length > 1 ? 's' : ''}
              </span>
            </>
          ) : content ? (
            <>
              <div className="w-2 h-2 rounded-full bg-green-500"></div>
              <span className="text-xs font-medium text-green-600">Valid</span>
            </>
          ) : (
            <>
              <div className="w-2 h-2 rounded-full bg-gray-400"></div>
              <span className="text-xs font-medium text-gray-500">No content</span>
            </>
          )}
        </div>

        {isDirty && <span className="text-xs text-orange-600 font-medium">● Unsaved changes</span>}
      </div>

      {/* Validation Errors Panel */}
      {validationErrors.length > 0 && (
        <div className="px-4 py-2 bg-red-50 border-b border-red-200 max-h-32 overflow-y-auto flex-shrink-0">
          <div className="space-y-1">
            {validationErrors.map((error) => (
              <div
                key={`${error.field}-${error.message}`}
                className="flex items-start gap-2 text-xs"
              >
                <svg
                  className="w-4 h-4 text-red-500 flex-shrink-0 mt-0.5"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                  role="img"
                  aria-label="Error icon"
                >
                  <title>Error icon</title>
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                    clipRule="evenodd"
                  />
                </svg>
                <div>
                  <span className="font-semibold text-red-700">{error.field}:</span>{' '}
                  <span className="text-red-600">{error.message}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Monaco Editor */}
      <div className="flex-1 overflow-hidden">
        <Editor
          height="100%"
          language={format}
          value={content}
          onChange={(value) => setContent(value || '')}
          theme="vs-light"
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            lineNumbers: 'on',
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: 2,
            wordWrap: 'on',
            formatOnPaste: true,
            formatOnType: true,
          }}
        />
      </div>
    </div>
  );
}
