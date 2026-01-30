import * as Diff from 'diff';
import { useMemo } from 'react';

interface DiffViewerProps {
  oldContent: string;
  newContent: string;
  format?: 'json' | 'yaml';
}

type ChangeType = 'added' | 'removed' | 'unchanged';

interface DiffLine {
  type: ChangeType;
  content: string;
  lineNumber?: number;
  oldLineNumber?: number;
  newLineNumber?: number;
}

export function DiffViewer({ oldContent, newContent }: DiffViewerProps) {
  const diffLines = useMemo(() => {
    // If no old content, show everything as added
    if (!oldContent || oldContent.trim() === '') {
      const lines = newContent.split('\n');
      return lines.map((line, idx) => ({
        type: 'added' as ChangeType,
        content: line,
        newLineNumber: idx + 1,
      }));
    }

    // Calculate diff
    const changes = Diff.diffLines(oldContent, newContent);
    const result: DiffLine[] = [];
    let oldLineNum = 1;
    let newLineNum = 1;

    changes.forEach((change) => {
      const lines = change.value.split('\n');
      // Remove last empty line if exists
      if (lines[lines.length - 1] === '') {
        lines.pop();
      }

      lines.forEach((line) => {
        if (change.added) {
          result.push({
            type: 'added',
            content: line,
            newLineNumber: newLineNum++,
          });
        } else if (change.removed) {
          result.push({
            type: 'removed',
            content: line,
            oldLineNumber: oldLineNum++,
          });
        } else {
          result.push({
            type: 'unchanged',
            content: line,
            oldLineNumber: oldLineNum++,
            newLineNumber: newLineNum++,
          });
        }
      });
    });

    return result;
  }, [oldContent, newContent]);

  const stats = useMemo(() => {
    const added = diffLines.filter((l) => l.type === 'added').length;
    const removed = diffLines.filter((l) => l.type === 'removed').length;
    return { added, removed };
  }, [diffLines]);

  return (
    <div className="flex flex-col h-full bg-white">
      {/* Diff Stats Header */}
      <div className="flex items-center gap-4 px-4 py-2 bg-gray-50 border-b border-gray-200 flex-shrink-0">
        <div className="flex items-center gap-2">
          <svg
            className="w-4 h-4 text-gray-600"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            aria-label="Diff icon"
          >
            <title>Proposed Changes</title>
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
            />
          </svg>
          <span className="text-sm font-medium text-gray-700">Proposed Changes</span>
        </div>

        <div className="flex items-center gap-3 text-xs">
          {stats.added > 0 && (
            <div className="flex items-center gap-1 text-green-700 font-medium">
              <span className="text-lg leading-none">+</span>
              <span>
                {stats.added} addition{stats.added > 1 ? 's' : ''}
              </span>
            </div>
          )}
          {stats.removed > 0 && (
            <div className="flex items-center gap-1 text-red-700 font-medium">
              <span className="text-lg leading-none">−</span>
              <span>
                {stats.removed} deletion{stats.removed > 1 ? 's' : ''}
              </span>
            </div>
          )}
          {stats.added === 0 && stats.removed === 0 && (
            <span className="text-gray-500">No changes</span>
          )}
        </div>
      </div>

      {/* Diff Content */}
      <div className="flex-1 overflow-auto font-mono text-xs">
        <table className="w-full border-collapse">
          <tbody>
            {diffLines.map((line, idx) => (
              <tr
                key={idx}
                className={
                  line.type === 'added'
                    ? 'bg-green-50 hover:bg-green-100'
                    : line.type === 'removed'
                      ? 'bg-red-50 hover:bg-red-100'
                      : 'hover:bg-gray-50'
                }
              >
                {/* Old Line Number */}
                <td
                  className={`w-12 px-2 py-0.5 text-right select-none border-r ${
                    line.type === 'added'
                      ? 'bg-green-100 text-green-700 border-green-200'
                      : line.type === 'removed'
                        ? 'bg-red-100 text-red-700 border-red-200'
                        : 'bg-gray-50 text-gray-500 border-gray-200'
                  }`}
                >
                  {'oldLineNumber' in line ? line.oldLineNumber || '' : ''}
                </td>

                {/* New Line Number */}
                <td
                  className={`w-12 px-2 py-0.5 text-right select-none border-r ${
                    line.type === 'added'
                      ? 'bg-green-100 text-green-700 border-green-200'
                      : line.type === 'removed'
                        ? 'bg-red-100 text-red-700 border-red-200'
                        : 'bg-gray-50 text-gray-500 border-gray-200'
                  }`}
                >
                  {'newLineNumber' in line ? line.newLineNumber || '' : ''}
                </td>

                {/* Change Indicator */}
                <td
                  className={`w-6 px-1 py-0.5 text-center font-bold select-none ${
                    line.type === 'added'
                      ? 'text-green-700'
                      : line.type === 'removed'
                        ? 'text-red-700'
                        : 'text-gray-400'
                  }`}
                >
                  {line.type === 'added' ? '+' : line.type === 'removed' ? '−' : ''}
                </td>

                {/* Line Content */}
                <td
                  className={`px-3 py-0.5 whitespace-pre ${
                    line.type === 'added'
                      ? 'text-green-900'
                      : line.type === 'removed'
                        ? 'text-red-900'
                        : 'text-gray-800'
                  }`}
                >
                  {line.content || ' '}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
