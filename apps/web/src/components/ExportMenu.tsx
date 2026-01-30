import { useEffect, useRef, useState } from 'react';
import { useContractStore } from '../stores/contract';
import { useEditorStore } from '../stores/editor';

export function ExportMenu() {
  const [isOpen, setIsOpen] = useState(false);
  const [copied, setCopied] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);
  const { content, format } = useEditorStore();
  const { metadata } = useContractStore();

  // Close menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isOpen]);

  const handleDownload = (downloadFormat: 'json' | 'yaml') => {
    const extension = downloadFormat === 'json' ? 'json' : 'yaml';
    const mimeType = downloadFormat === 'json' ? 'application/json' : 'text/yaml';

    // Create filename from contract name
    const filename = `${metadata.name.toLowerCase().replace(/\s+/g, '-')}.${extension}`;

    // Create blob and download
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    setIsOpen(false);
  };

  const handleCopyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error('Failed to copy:', error);
    }
  };

  const handleDownloadWithMetadata = () => {
    const exportData = {
      metadata: {
        name: metadata.name,
        description: metadata.description,
        owner: metadata.owner,
        tags: metadata.tags,
        createdAt: metadata.createdAt,
        modifiedAt: metadata.modifiedAt,
        exportedAt: new Date().toISOString(),
      },
      contract: content,
      format,
    };

    const filename = `${metadata.name.toLowerCase().replace(/\s+/g, '-')}-full.json`;
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    setIsOpen(false);
  };

  return (
    <div className="relative" ref={menuRef}>
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="px-4 py-1.5 bg-white border-2 border-red-600 text-red-600 rounded-lg hover:bg-red-50 transition-all font-medium shadow-sm flex items-center gap-2 text-sm"
        aria-label="Export contract"
        aria-expanded={isOpen}
        aria-haspopup="menu"
      >
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"
          />
        </svg>
        Export
      </button>

      {isOpen && (
        <div
          className="absolute right-0 mt-2 w-64 bg-white rounded-lg shadow-xl border border-gray-200 py-2 z-50"
          role="menu"
        >
          {/* Download as YAML */}
          <button
            type="button"
            onClick={() => handleDownload('yaml')}
            className="w-full px-4 py-2 text-left hover:bg-gray-50 flex items-center gap-3 text-sm"
            role="menuitem"
          >
            <svg
              className="w-5 h-5 text-gray-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"
              />
            </svg>
            <div>
              <div className="font-medium text-gray-900">Download as YAML</div>
              <div className="text-xs text-gray-500">Contract only (.yaml)</div>
            </div>
          </button>

          {/* Download as JSON */}
          <button
            type="button"
            onClick={() => handleDownload('json')}
            className="w-full px-4 py-2 text-left hover:bg-gray-50 flex items-center gap-3 text-sm"
            role="menuitem"
          >
            <svg
              className="w-5 h-5 text-gray-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"
              />
            </svg>
            <div>
              <div className="font-medium text-gray-900">Download as JSON</div>
              <div className="text-xs text-gray-500">Contract only (.json)</div>
            </div>
          </button>

          <div className="my-2 border-t border-gray-200"></div>

          {/* Download with metadata */}
          <button
            type="button"
            onClick={handleDownloadWithMetadata}
            className="w-full px-4 py-2 text-left hover:bg-gray-50 flex items-center gap-3 text-sm"
            role="menuitem"
          >
            <svg
              className="w-5 h-5 text-gray-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
              />
            </svg>
            <div>
              <div className="font-medium text-gray-900">Full Export</div>
              <div className="text-xs text-gray-500">With metadata (.json)</div>
            </div>
          </button>

          <div className="my-2 border-t border-gray-200"></div>

          {/* Copy to clipboard */}
          <button
            type="button"
            onClick={handleCopyToClipboard}
            className="w-full px-4 py-2 text-left hover:bg-gray-50 flex items-center gap-3 text-sm"
            role="menuitem"
          >
            {copied ? (
              <>
                <svg
                  className="w-5 h-5 text-green-600"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M5 13l4 4L19 7"
                  />
                </svg>
                <div>
                  <div className="font-medium text-green-600">Copied!</div>
                  <div className="text-xs text-gray-500">Contract in clipboard</div>
                </div>
              </>
            ) : (
              <>
                <svg
                  className="w-5 h-5 text-gray-600"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3"
                  />
                </svg>
                <div>
                  <div className="font-medium text-gray-900">Copy to Clipboard</div>
                  <div className="text-xs text-gray-500">Contract content</div>
                </div>
              </>
            )}
          </button>
        </div>
      )}
    </div>
  );
}
