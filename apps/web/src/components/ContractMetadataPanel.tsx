import { useState } from 'react';
import { useContractStore } from '../stores/contract';

export function ContractMetadataPanel() {
  const { metadata, setName, setDescription, setOwner, addTag, removeTag } = useContractStore();
  const [newTag, setNewTag] = useState('');
  const [isExpanded, setIsExpanded] = useState(false);

  const handleAddTag = () => {
    if (newTag.trim()) {
      addTag(newTag.trim().toLowerCase());
      setNewTag('');
    }
  };

  const formatDate = (isoString: string) => {
    return new Date(isoString).toLocaleString('es-ES', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div className="bg-white border-b border-gray-200">
      {/* Collapsed Header */}
      <button
        type="button"
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-6 py-3 flex items-center justify-between hover:bg-gray-50 transition-colors"
      >
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center">
            <svg
              className="w-5 h-5 text-white"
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
          </div>
          <div className="text-left">
            <h3 className="text-sm font-bold text-gray-900">{metadata.name}</h3>
            <p className="text-xs text-gray-500">{metadata.description || 'No description'}</p>
          </div>
        </div>
        <svg
          className={`w-5 h-5 text-gray-400 transition-transform ${isExpanded ? 'rotate-180' : ''}`}
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {/* Expanded Content */}
      {isExpanded && (
        <div className="px-6 pb-4 space-y-4 border-t border-gray-100">
          {/* Name */}
          <div>
            <label htmlFor="contract-name" className="block text-xs font-medium text-gray-700 mb-1">
              Contract Name
            </label>
            <input
              id="contract-name"
              type="text"
              value={metadata.name}
              onChange={(e) => setName(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm"
              placeholder="e.g., Retail Sales Pipeline"
            />
          </div>

          {/* Description */}
          <div>
            <label
              htmlFor="contract-description"
              className="block text-xs font-medium text-gray-700 mb-1"
            >
              Description
            </label>
            <textarea
              id="contract-description"
              value={metadata.description}
              onChange={(e) => setDescription(e.target.value)}
              rows={2}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm resize-none"
              placeholder="Brief description of this contract..."
            />
          </div>

          {/* Owner */}
          <div>
            <label
              htmlFor="contract-owner"
              className="block text-xs font-medium text-gray-700 mb-1"
            >
              Owner / Team
            </label>
            <input
              id="contract-owner"
              type="text"
              value={metadata.owner}
              onChange={(e) => setOwner(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent text-sm"
              placeholder="e.g., Data Engineering Team"
            />
          </div>

          {/* Tags */}
          <div>
            <div className="block text-xs font-medium text-gray-700 mb-1">Tags</div>
            <div className="flex flex-wrap gap-2 mb-2" aria-label="Tags list">
              {metadata.tags.map((tag) => (
                <span
                  key={tag}
                  className="inline-flex items-center gap-1 px-2 py-1 bg-red-100 text-red-700 rounded-md text-xs font-medium"
                >
                  {tag}
                  <button
                    type="button"
                    onClick={() => removeTag(tag)}
                    className="hover:text-red-900"
                    aria-label={`Remove tag ${tag}`}
                  >
                    <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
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
              >
                Add
              </button>
            </div>
          </div>

          {/* Metadata */}
          <div className="pt-3 border-t border-gray-200 grid grid-cols-2 gap-3 text-xs">
            <div>
              <span className="text-gray-500">Created:</span>
              <span className="ml-2 text-gray-700 font-medium">
                {formatDate(metadata.createdAt)}
              </span>
            </div>
            <div>
              <span className="text-gray-500">Modified:</span>
              <span className="ml-2 text-gray-700 font-medium">
                {formatDate(metadata.modifiedAt)}
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
