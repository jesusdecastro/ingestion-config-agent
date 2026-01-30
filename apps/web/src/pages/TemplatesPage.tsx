export function TemplatesPage() {
  return (
    <div className="max-w-6xl mx-auto">
      <h1 className="text-4xl font-bold mb-8">Templates</h1>

      <div className="grid md:grid-cols-3 gap-6">
        {/* TODO: Fetch from API */}
        <div className="card p-6">
          <div className="text-3xl mb-3">🏦</div>
          <h3 className="text-xl font-semibold mb-2">Finance</h3>
          <p className="text-gray-600 mb-4">Templates for financial data contracts</p>
          <button type="button" className="btn btn-primary w-full">
            View Templates
          </button>
        </div>

        <div className="card p-6">
          <div className="text-3xl mb-3">🏥</div>
          <h3 className="text-xl font-semibold mb-2">Healthcare</h3>
          <p className="text-gray-600 mb-4">HIPAA-compliant healthcare templates</p>
          <button type="button" className="btn btn-primary w-full">
            View Templates
          </button>
        </div>

        <div className="card p-6">
          <div className="text-3xl mb-3">🛒</div>
          <h3 className="text-xl font-semibold mb-2">Retail</h3>
          <p className="text-gray-600 mb-4">E-commerce and retail data templates</p>
          <button type="button" className="btn btn-primary w-full">
            View Templates
          </button>
        </div>
      </div>
    </div>
  );
}
