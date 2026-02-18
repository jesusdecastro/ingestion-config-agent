import Editor from '@monaco-editor/react';
import { useEffect, useState } from 'react';
import yaml from 'js-yaml';
import { agentAPI } from '../lib/api';
import { useEditorStore } from '../stores/editor';

interface ValidationError {
  field: string;
  message: string;
  line?: number;
}

interface SyntaxError {
  message: string;
  line?: number;
}

/**
 * Validate JSON/YAML syntax.
 */
function validateSyntax(content: string, format: 'json' | 'yaml'): SyntaxError | null {
  if (!content || content.trim() === '') {
    return null;
  }

  try {
    if (format === 'json') {
      JSON.parse(content);
    } else {
      yaml.load(content);
    }
    return null;
  } catch (error: any) {
    const lineMatch = error.message?.match(/line (\d+)/i);
    return {
      message: error.message || 'Invalid syntax',
      line: lineMatch ? parseInt(lineMatch[1], 10) : undefined,
    };
  }
}

export function CodeEditor() {
  const { content, format, setContent, isDirty } = useEditorStore();
  const [validationErrors, setValidationErrors] = useState<ValidationError[]>([]);
  const [syntaxError, setSyntaxError] = useState<SyntaxError | null>(null);
  const [isValidating, setIsValidating] = useState(false);
  const [lastValidated, setLastValidated] = useState<string>('');
  const [errorsExpanded, setErrorsExpanded] = useState(true);

  // Validate syntax immediately on content change
  useEffect(() => {
    const error = validateSyntax(content, format);
    setSyntaxError(error);
  }, [content, format]);

  // Auto-validate ODCS schema on content change (debounced)
  useEffect(() => {
    // Skip if content hasn't changed, is empty, or has syntax errors
    if (!content || content === lastValidated || syntaxError) {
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
  }, [content, format, lastValidated, syntaxError]);

  return (
    <div className="flex flex-col h-full">
      {/* Validation Status Bar */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-gray-200 bg-gray-50 flex-shrink-0">
        <div className="flex items-center gap-3">
          {/* Status Indicator */}
          <div className="flex items-center gap-2">
            {syntaxError ? (
              <>
                <svg
                  className="w-4 h-4 text-red-500"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                    clipRule="evenodd"
                  />
                </svg>
                <span className="text-xs font-medium text-red-600">Syntax error</span>
              </>
            ) : isValidating ? (
              <>
                <svg
                  className="w-4 h-4 text-yellow-500 animate-spin"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  ></circle>
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  ></path>
                </svg>
                <span className="text-xs font-medium text-gray-600">Validating schema...</span>
              </>
            ) : validationErrors.length > 0 ? (
              <>
                <svg
                  className="w-4 h-4 text-orange-500"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fillRule="evenodd"
                    d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                    clipRule="evenodd"
                  />
                </svg>
                <span className="text-xs font-medium text-orange-600">
                  {validationErrors.length} schema error{validationErrors.length > 1 ? 's' : ''}
                </span>
              </>
            ) : content ? (
              <>
                <svg
                  className="w-4 h-4 text-green-500"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                    clipRule="evenodd"
                  />
                </svg>
                <span className="text-xs font-medium text-green-600">Valid</span>
              </>
            ) : (
              <>
                <svg
                  className="w-4 h-4 text-gray-400"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fillRule="evenodd"
                    d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                    clipRule="evenodd"
                  />
                </svg>
                <span className="text-xs font-medium text-gray-500">No content</span>
              </>
            )}
          </div>

          {/* Error Toggle Button */}
          {(syntaxError || validationErrors.length > 0) && (
            <button
              type="button"
              onClick={() => setErrorsExpanded(!errorsExpanded)}
              className={`flex items-center gap-1 px-2 py-1 text-xs font-medium rounded transition-colors ${
                syntaxError
                  ? 'text-red-600 hover:bg-red-50'
                  : 'text-orange-600 hover:bg-orange-50'
              }`}
              title={errorsExpanded ? 'Hide errors' : 'Show errors'}
            >
              <svg
                className={`w-3 h-3 transition-transform ${errorsExpanded ? 'rotate-180' : ''}`}
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M19 9l-7 7-7-7"
                />
              </svg>
              {errorsExpanded ? 'Hide' : 'Show'} details
            </button>
          )}
        </div>

        {isDirty && (
          <div className="flex items-center gap-1.5">
            <div className="w-2 h-2 rounded-full bg-orange-500"></div>
            <span className="text-xs text-orange-600 font-medium">Unsaved changes</span>
          </div>
        )}
      </div>

      {/* Syntax Error Panel */}
      {syntaxError && errorsExpanded && (
        <div className="px-4 py-3 bg-red-50 border-b border-red-200 flex-shrink-0 animate-slideDown">
          <div className="flex items-start gap-2 p-2 bg-white rounded border border-red-200">
            <svg
              className="w-4 h-4 text-red-500 flex-shrink-0 mt-0.5"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                fillRule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                clipRule="evenodd"
              />
            </svg>
            <div className="flex-1 min-w-0">
              <div className="text-xs">
                <span className="font-semibold text-red-700">
                  {format.toUpperCase()} Syntax Error
                  {syntaxError.line && ` (line ${syntaxError.line})`}
                </span>
                <p className="text-red-600 mt-1">{syntaxError.message}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Validation Errors Panel - Collapsible */}
      {!syntaxError && validationErrors.length > 0 && errorsExpanded && (
        <div className="px-4 py-3 bg-orange-50 border-b border-orange-200 max-h-48 overflow-y-auto flex-shrink-0 animate-slideDown">
          <div className="space-y-2">
            {validationErrors.map((error, index) => (
              <div
                key={`${error.field}-${error.message}-${index}`}
                className="flex items-start gap-2 p-2 bg-white rounded border border-orange-200"
              >
                <svg
                  className="w-4 h-4 text-orange-500 flex-shrink-0 mt-0.5"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fillRule="evenodd"
                    d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                    clipRule="evenodd"
                  />
                </svg>
                <div className="flex-1 min-w-0">
                  <div className="text-xs">
                    <span className="font-semibold text-orange-700">{error.field}</span>
                    <span className="text-orange-600 ml-1">{error.message}</span>
                  </div>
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
