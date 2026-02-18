import { useEffect, useState } from 'react';
import { 
  Search, 
  Star, 
  TrendingUp, 
  FileText, 
  Eye,
  Download,
  Filter,
  X
} from 'lucide-react';
import { useEditorStore } from '../stores/editor';
import { useNavigate } from 'react-router-dom';

interface Template {
  id: string;
  name: string;
  description: string;
  category: {
    name: string;
    industry: string | null;
    use_case: string;
    complexity_level: string;
    tags: string[];
  };
  version: string;
  created_by: string;
  created_at: string;
  updated_at: string | null;
  is_custom: boolean;
  usage_count: number;
  popularity_score: number;
  average_rating: number | null;
}

interface TemplateDetail extends Template {
  content: any;
  usage_metrics: {
    usage_count: number;
    last_used: string | null;
    popularity_score: number;
    user_ratings: number[];
  };
  base_template_id: string | null;
}

const INDUSTRY_ICONS: Record<string, string> = {
  finance: '🏦',
  healthcare: '🏥',
  retail: '🛒',
  manufacturing: '🏭',
  technology: '💻',
  government: '🏛️',
  education: '🎓',
  custom: '⚙️',
};

const COMPLEXITY_COLORS: Record<string, string> = {
  beginner: 'bg-green-100 text-green-800',
  intermediate: 'bg-yellow-100 text-yellow-800',
  advanced: 'bg-red-100 text-red-800',
};

export function TemplatesPage() {
  const [templates, setTemplates] = useState<Template[]>([]);
  const [filteredTemplates, setFilteredTemplates] = useState<Template[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedIndustry, setSelectedIndustry] = useState<string | null>(null);
  const [selectedComplexity, setSelectedComplexity] = useState<string | null>(null);
  const [showFilters, setShowFilters] = useState(false);
  const [selectedTemplate, setSelectedTemplate] = useState<TemplateDetail | null>(null);
  const [showPreview, setShowPreview] = useState(false);

  const { setContent } = useEditorStore();
  const navigate = useNavigate();

  // Fetch templates
  useEffect(() => {
    fetchTemplates();
  }, []);

  // Apply filters
  useEffect(() => {
    let filtered = templates;

    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(
        (t) =>
          t.name.toLowerCase().includes(query) ||
          t.description.toLowerCase().includes(query) ||
          t.category.use_case.toLowerCase().includes(query)
      );
    }

    if (selectedIndustry) {
      filtered = filtered.filter((t) => t.category.industry === selectedIndustry);
    }

    if (selectedComplexity) {
      filtered = filtered.filter(
        (t) => t.category.complexity_level === selectedComplexity
      );
    }

    setFilteredTemplates(filtered);
  }, [templates, searchQuery, selectedIndustry, selectedComplexity]);

  const fetchTemplates = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/api/templates');
      if (!response.ok) throw new Error('Failed to fetch templates');
      const data = await response.json();
      setTemplates(data);
      setFilteredTemplates(data);
    } catch (error) {
      console.error('Error fetching templates:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchTemplateDetail = async (templateId: string) => {
    try {
      const response = await fetch(`http://localhost:8000/api/templates/${templateId}`);
      if (!response.ok) throw new Error('Failed to fetch template details');
      const data = await response.json();
      setSelectedTemplate(data);
      setShowPreview(true);
    } catch (error) {
      console.error('Error fetching template details:', error);
    }
  };

  const useTemplate = async (template: TemplateDetail) => {
    try {
      // Record usage
      await fetch(`http://localhost:8000/api/templates/${template.id}/use`, {
        method: 'POST',
      });

      // Load content into editor
      const content = JSON.stringify(template.content, null, 2);
      setContent(content);

      // Navigate to editor
      navigate('/editor');
    } catch (error) {
      console.error('Error using template:', error);
    }
  };

  const industries = Array.from(
    new Set(templates.map((t) => t.category.industry).filter((i): i is string => Boolean(i)))
  ).sort();

  const complexityLevels = ['beginner', 'intermediate', 'advanced'];

  const clearFilters = () => {
    setSearchQuery('');
    setSelectedIndustry(null);
    setSelectedComplexity(null);
  };

  const hasActiveFilters = searchQuery || selectedIndustry || selectedComplexity;

  return (
    <div className="max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">ODCS Templates</h1>
        <p className="text-gray-600">
          Browse and use pre-built DataContract templates for common use cases
        </p>
      </div>

      {/* Search and Filters */}
      <div className="mb-6 space-y-4">
        <div className="flex gap-4">
          {/* Search */}
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
            <input
              type="text"
              placeholder="Search templates..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
            />
          </div>

          {/* Filter Toggle */}
          <button
            type="button"
            onClick={() => setShowFilters(!showFilters)}
            className={`px-4 py-2 rounded-lg border flex items-center gap-2 ${
              showFilters || hasActiveFilters
                ? 'bg-red-50 border-red-500 text-red-700'
                : 'border-gray-300 hover:bg-gray-50'
            }`}
          >
            <Filter className="w-5 h-5" />
            Filters
            {hasActiveFilters && (
              <span className="bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                {[searchQuery, selectedIndustry, selectedComplexity].filter(Boolean).length}
              </span>
            )}
          </button>
        </div>

        {/* Filter Panel */}
        {showFilters && (
          <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
            <div className="grid md:grid-cols-2 gap-4">
              {/* Industry Filter */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Industry
                </label>
                <select
                  value={selectedIndustry ?? ''}
                  onChange={(e) => setSelectedIndustry(e.target.value || null)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
                >
                  <option value="">All Industries</option>
                  {industries.map((industry) => (
                    <option key={industry} value={industry}>
                      {INDUSTRY_ICONS[industry || 'custom']} {industry}
                    </option>
                  ))}
                </select>
              </div>

              {/* Complexity Filter */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Complexity Level
                </label>
                <select
                  value={selectedComplexity ?? ''}
                  onChange={(e) => setSelectedComplexity(e.target.value || null)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
                >
                  <option value="">All Levels</option>
                  {complexityLevels.map((level) => (
                    <option key={level} value={level}>
                      {level.charAt(0).toUpperCase() + level.slice(1)}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {hasActiveFilters && (
              <button
                type="button"
                onClick={clearFilters}
                className="mt-4 text-sm text-red-600 hover:text-red-700 flex items-center gap-1"
              >
                <X className="w-4 h-4" />
                Clear all filters
              </button>
            )}
          </div>
        )}
      </div>

      {/* Results Count */}
      <div className="mb-4 text-sm text-gray-600">
        Showing {filteredTemplates.length} of {templates.length} templates
      </div>

      {/* Templates Grid */}
      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-red-500" />
          <p className="mt-4 text-gray-600">Loading templates...</p>
        </div>
      ) : filteredTemplates.length === 0 ? (
        <div className="text-center py-12 bg-gray-50 rounded-lg">
          <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <p className="text-gray-600 mb-2">No templates found</p>
          {hasActiveFilters && (
            <button
              type="button"
              onClick={clearFilters}
              className="text-red-600 hover:text-red-700"
            >
              Clear filters
            </button>
          )}
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredTemplates.map((template) => (
            <div
              key={template.id}
              className="card p-6 hover:shadow-lg transition-shadow cursor-pointer"
              onClick={() => fetchTemplateDetail(template.id)}
            >
              {/* Header */}
              <div className="flex items-start justify-between mb-3">
                <div className="text-3xl">
                  {INDUSTRY_ICONS[template.category.industry || 'custom']}
                </div>
                <span
                  className={`text-xs px-2 py-1 rounded-full ${
                    COMPLEXITY_COLORS[template.category.complexity_level]
                  }`}
                >
                  {template.category.complexity_level}
                </span>
              </div>

              {/* Title */}
              <h3 className="text-xl font-semibold mb-2">{template.name}</h3>

              {/* Description */}
              <p className="text-gray-600 text-sm mb-4 line-clamp-2">
                {template.description}
              </p>

              {/* Use Case */}
              <div className="text-xs text-gray-500 mb-4">
                {template.category.use_case}
              </div>

              {/* Stats */}
              <div className="flex items-center gap-4 text-sm text-gray-600 mb-4">
                <div className="flex items-center gap-1">
                  <TrendingUp className="w-4 h-4" />
                  <span>{template.usage_count}</span>
                </div>
                {template.average_rating && (
                  <div className="flex items-center gap-1">
                    <Star className="w-4 h-4 fill-yellow-400 text-yellow-400" />
                    <span>{template.average_rating.toFixed(1)}</span>
                  </div>
                )}
              </div>

              {/* Action */}
              <button
                type="button"
                className="btn btn-primary w-full flex items-center justify-center gap-2"
                onClick={(e) => {
                  e.stopPropagation();
                  fetchTemplateDetail(template.id);
                }}
              >
                <Eye className="w-4 h-4" />
                Preview
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Preview Modal */}
      {showPreview && selectedTemplate && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-hidden flex flex-col">
            {/* Modal Header */}
            <div className="p-6 border-b border-gray-200">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="text-3xl">
                      {INDUSTRY_ICONS[selectedTemplate.category.industry || 'custom']}
                    </span>
                    <h2 className="text-2xl font-bold">{selectedTemplate.name}</h2>
                  </div>
                  <p className="text-gray-600">{selectedTemplate.description}</p>
                </div>
                <button
                  type="button"
                  onClick={() => setShowPreview(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <X className="w-6 h-6" />
                </button>
              </div>

              {/* Metadata */}
              <div className="flex items-center gap-4 mt-4 text-sm">
                <span
                  className={`px-2 py-1 rounded-full ${
                    COMPLEXITY_COLORS[selectedTemplate.category.complexity_level]
                  }`}
                >
                  {selectedTemplate.category.complexity_level}
                </span>
                <span className="text-gray-600">
                  {selectedTemplate.category.industry}
                </span>
                <span className="text-gray-600">
                  {selectedTemplate.category.use_case}
                </span>
                <div className="flex items-center gap-1 text-gray-600">
                  <TrendingUp className="w-4 h-4" />
                  {selectedTemplate.usage_count} uses
                </div>
                {selectedTemplate.average_rating && (
                  <div className="flex items-center gap-1">
                    <Star className="w-4 h-4 fill-yellow-400 text-yellow-400" />
                    {selectedTemplate.average_rating.toFixed(1)}
                  </div>
                )}
              </div>
            </div>

            {/* Modal Body */}
            <div className="flex-1 overflow-y-auto p-6">
              <h3 className="font-semibold mb-2">Template Content</h3>
              <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm">
                {JSON.stringify(selectedTemplate.content, null, 2)}
              </pre>
            </div>

            {/* Modal Footer */}
            <div className="p-6 border-t border-gray-200 flex gap-3">
              <button
                type="button"
                onClick={() => setShowPreview(false)}
                className="btn btn-secondary flex-1"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => useTemplate(selectedTemplate)}
                className="btn btn-primary flex-1 flex items-center justify-center gap-2"
              >
                <Download className="w-4 h-4" />
                Use Template
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
