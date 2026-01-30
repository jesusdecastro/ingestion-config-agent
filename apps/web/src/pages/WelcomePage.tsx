import { Link, useNavigate } from 'react-router-dom';

export function WelcomePage() {
  const navigate = useNavigate();

  const quickActions = [
    {
      title: 'New Contract',
      description: 'Start from scratch with AI guidance',
      icon: (
        <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
        </svg>
      ),
      action: () => navigate('/editor'),
      color: 'from-red-500 to-red-600',
    },
    {
      title: 'From Template',
      description: 'Use industry-specific templates',
      icon: (
        <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
          />
        </svg>
      ),
      action: () => navigate('/templates'),
      color: 'from-blue-500 to-blue-600',
    },
    {
      title: 'Import File',
      description: 'Upload existing YAML or JSON',
      icon: (
        <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
          />
        </svg>
      ),
      action: () => {
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = '.json,.yaml,.yml';
        input.onchange = (e) => {
          const file = (e.target as HTMLInputElement).files?.[0];
          if (file) {
            const reader = new FileReader();
            reader.onload = () => {
              // TODO: Load content into editor
              navigate('/editor');
            };
            reader.readAsText(file);
          }
        };
        input.click();
      },
      color: 'from-green-500 to-green-600',
    },
  ];

  /* const learningResources = [
    {
      title: 'ODCS Specification Guide',
      type: 'Documentation',
      icon: '📖',
      url: 'https://github.com/bitol-io/open-data-contract-standard',
    },
    {
      title: 'Creating Your First Contract',
      type: 'Tutorial',
      icon: '🎓',
      url: '#',
    },
    {
      title: 'Data Quality Best Practices',
      type: 'Guide',
      icon: '💡',
      url: '#',
    },
  ]; */

  const popularTemplates = [
    { name: 'Finance', count: 12, icon: '🏦' },
    { name: 'Healthcare', count: 8, icon: '🏥' },
    { name: 'Retail', count: 10, icon: '🛒' },
    { name: 'Technology', count: 15, icon: '💻' },
  ];

  return (
    <div className="h-full overflow-y-auto">
      <div className="max-w-6xl mx-auto p-6 space-y-6">
        {/* Hero Section - Compact */}
        <div className="text-center space-y-2">
          <h1 className="text-4xl font-bold text-gray-900">
            Welcome to <span className="text-red-600">ODCS IDE</span>
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Create production-ready DataContracts with AI-powered assistance
          </p>
        </div>

        {/* Quick Actions */}
        <div>
          <h2 className="text-xl font-bold text-gray-900 mb-3">Quick Start</h2>
          <div className="grid md:grid-cols-3 gap-3">
            {quickActions.map((action, index) => (
              <button
                type="button"
                key={index}
                onClick={action.action}
                className="group relative overflow-hidden bg-white rounded-xl border-2 border-gray-200 hover:border-red-500 transition-all p-4 text-left shadow-sm hover:shadow-md"
              >
                <div
                  className={`absolute top-0 right-0 w-20 h-20 bg-gradient-to-br ${action.color} opacity-10 rounded-full -mr-10 -mt-10 group-hover:scale-150 transition-transform`}
                ></div>
                <div className="relative">
                  <div
                    className={`w-12 h-12 rounded-lg bg-gradient-to-br ${action.color} flex items-center justify-center text-white mb-3 group-hover:scale-110 transition-transform`}
                  >
                    {action.icon}
                  </div>
                  <h3 className="text-base font-semibold text-gray-900 mb-1">{action.title}</h3>
                  <p className="text-sm text-gray-600">{action.description}</p>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Two Column Layout */}
        <div className="grid md:grid-cols-2 gap-4">
          {/* Recent Contracts */}
          <div className="bg-white rounded-xl border border-gray-200 p-4 shadow-sm">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-lg font-bold text-gray-900">Recent Contracts</h2>
              <Link to="/editor" className="text-sm text-red-600 hover:text-red-700 font-medium">
                View all →
              </Link>
            </div>
            <div className="space-y-2">
              {[
                { name: 'customer_data_v2.yaml', time: '2 hours ago', format: 'yaml' },
                { name: 'orders_pipeline.json', time: 'Yesterday', format: 'json' },
                { name: 'inventory_sync.yaml', time: '3 days ago', format: 'yaml' },
              ].map((contract, index) => (
                <button
                  type="button"
                  key={index}
                  onClick={() => navigate('/editor')}
                  className="w-full flex items-center justify-between p-2 hover:bg-gray-50 rounded-lg transition-colors group"
                >
                  <div className="flex items-center gap-2">
                    <div className="w-8 h-8 rounded-lg bg-gray-100 flex items-center justify-center group-hover:bg-red-50 transition-colors">
                      <svg
                        className="w-4 h-4 text-gray-600 group-hover:text-red-600"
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
                    </div>
                    <div className="text-left">
                      <div className="text-sm font-medium text-gray-900">{contract.name}</div>
                      <div className="text-xs text-gray-500">{contract.time}</div>
                    </div>
                  </div>
                  <span className="text-xs font-mono text-gray-500 uppercase">
                    {contract.format}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* Popular Templates */}
          <div className="bg-white rounded-xl border border-gray-200 p-4 shadow-sm">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-lg font-bold text-gray-900">Popular Templates</h2>
              <Link to="/templates" className="text-sm text-red-600 hover:text-red-700 font-medium">
                Browse all →
              </Link>
            </div>
            <div className="grid grid-cols-2 gap-2">
              {popularTemplates.map((template, index) => (
                <Link
                  key={index}
                  to="/templates"
                  className="p-3 border-2 border-gray-200 hover:border-red-500 rounded-lg transition-all group"
                >
                  <div className="text-2xl mb-1">{template.icon}</div>
                  <div className="text-sm font-semibold text-gray-900 group-hover:text-red-600">
                    {template.name}
                  </div>
                  <div className="text-xs text-gray-500">{template.count} templates</div>
                </Link>
              ))}
            </div>
          </div>
        </div>

        {/* Getting Started Guide - Compact */}
        <div className="bg-gradient-to-r from-red-50 to-orange-50 rounded-xl border border-red-200 p-4">
          <div className="flex items-start gap-3">
            <div className="w-10 h-10 rounded-lg bg-red-600 flex items-center justify-center flex-shrink-0">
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
                  d="M13 10V3L4 14h7v7l9-11h-7z"
                />
              </svg>
            </div>
            <div className="flex-1">
              <h3 className="text-base font-bold text-gray-900 mb-1">New to ODCS?</h3>
              <p className="text-sm text-gray-700 mb-2">
                Get started with our interactive tutorial that walks you through creating your first
                DataContract.
              </p>
              <button
                type="button"
                className="px-3 py-1.5 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors font-medium text-sm"
              >
                Start Tutorial
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
