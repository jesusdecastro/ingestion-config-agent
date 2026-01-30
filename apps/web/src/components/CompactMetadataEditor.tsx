import { useEffect, useRef, useState } from 'react';
import { useContractStore } from '../stores/contract';

export function CompactMetadataEditor() {
  const { metadata, setName, setOwner, addTag, removeTag } = useContractStore();
  const [isOpen, setIsOpen] = useState(false);
  const [newTag, setNewTag] = useState('');
  const menuRef = useRef<HTMLDivElement>(null);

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

  const handleAddTag = () => {
    if (newTag.trim()) {
      addTag(newTag.trim().toLowerCase());
      setNewTag('');
    }
  };

  return (
    <div className="relative" ref={menuRef}>
      {/* Compact Button */}
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="px-3 py-1.5 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-all font-medium text-sm flex items-center gap-2"
        title="Contract metadata"
        aria-label="Contract metadata"
        aria-expanded={isOpen}
        aria-haspopup="menu"
      >
        <svg
          className="w-4 h-4 text-gray-600"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          aria-label="Metadata icon"
        >
          <title>Metadata</title>
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"
          />
        </svg>
        <span className="hidden lg:inline">{metadata.name}</span>
        <svg
          className="w-4 h-4"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          aria-label="Dropdown arrow"
        >
          <title>Dropdown</title>
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {/* Dropdown Menu */}
      {isOpen && (
        <div
          className="absolute right-0 mt-2 w-96 bg-white rounded-lg shadow-xl border border-gray-200 py-3 z-50"
          role="menu"
        >
          <div className="px-4 pb-2 border-b border-gray-200">
            <h3 className="text-sm font-bold text-gray-900">Contract Metadata</h3>
          </div>

          <div className="px-4 py-3 space-y-3">
            {/* Name */}
            <div>
              <label
                htmlFor="metadata-name"
                className="block text-xs font-medium text-gray-700 mb-1"
              >
                Name
              </label>
              <input
                id="metadata-name"
                type="text"
                value={metadata.name}
                onChange={(e) => setName(e.target.value)}
                className="w-full px-3 py-1.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm"
                placeholder="e.g., Retail Sales Pipeline"
              />
            </div>

            {/* Owner */}
            <div>
              <label
                htmlFor="metadata-owner"
                className="block text-xs font-medium text-gray-700 mb-1"
              >
                Owner / Team
              </label>
              <input
                id="metadata-owner"
                type="text"
                value={metadata.owner}
                onChange={(e) => setOwner(e.target.value)}
                className="w-full px-3 py-1.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm"
                placeholder="e.g., Data Engineering"
              />
            </div>

            {/* Tags */}
            <div>
              <label
                htmlFor="metadata-tags"
                className="block text-xs font-medium text-gray-700 mb-1"
              >
                Tags
              </label>
              <div className="flex flex-wrap gap-1.5 mb-2">
                {metadata.tags.map((tag) => (
                  <span
                    key={tag}
                    className="inline-flex items-center gap-1 px-2 py-0.5 bg-red-100 text-red-700 rounded text-xs font-medium"
                  >
                    {tag}
                    <button
                      type="button"
                      onClick={() => removeTag(tag)}
                      className="hover:text-red-900"
                      aria-label={`Remove tag ${tag}`}
                    >
                      <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                        <title>Remove</title>
                        <path
                          fillRule="evenodd"
                          d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                          clipRule="evenodd"
                        />
                      </svg>
                    </button>
                  </span>
                ))}
              </div>
              <div className="flex gap-2">
                <input
                  id="metadata-tags"
                  type="text"
                  value={newTag}
                  onChange={(e) => setNewTag(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddTag()}
                  className="flex-1 px-3 py-1.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm"
                  placeholder="Add tag..."
                  aria-label="Add new tag"
                />
                <button
                  type="button"
                  onClick={handleAddTag}
                  className="px-3 py-1.5 bg-red-600 text-white rounded-lg hover:bg-red-700 text-sm font-medium"
                  aria-label="Add tag"
                >
                  Add
                </button>
              </div>
            </div>

            {/* Timestamps */}
            <div className="pt-2 border-t border-gray-200 text-xs text-gray-500">
              <div className="flex justify-between">
                <span>Created:</span>
                <span className="font-medium text-gray-700">
                  {new Date(metadata.createdAt).toLocaleDateString('es-ES')}
                </span>
              </div>
              <div className="flex justify-between mt-1">
                <span>Modified:</span>
                <span className="font-medium text-gray-700">
                  {new Date(metadata.modifiedAt).toLocaleDateString('es-ES')}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
