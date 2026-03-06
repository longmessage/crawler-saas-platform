'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { Spider, Plus, Trash2, Loader2, ArrowLeft } from 'lucide-react';
import { crawlersApi, projectsApi } from '@/lib/api';
import toast from 'react-hot-toast';

const crawlerTypes = [
  { value: 'generic', label: 'Generic', description: 'Basic web scraping' },
  { value: 'ecommerce', label: 'E-commerce', description: 'Product scraping' },
  { value: 'news', label: 'News', description: 'News articles' },
  { value: 'social', label: 'Social Media', description: 'Social platforms' },
];

export default function NewCrawlerPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [projects, setProjects] = useState<any[]>([]);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    project_id: '',
    crawler_type: 'generic',
    start_url: '',
    allowed_domains: '',
    selectors: [{ field_name: '', selector: '', attribute: 'text', multiple: false }],
    selector_type: 'css',
    max_pages: 10,
    render_javascript: false,
    wait_for_selector: '',
    use_proxy: false,
    requests_per_second: 1,
  });

  // Load projects on mount
  useState(() => {
    projectsApi.list({ page_size: 100 }).then(res => setProjects(res.data.items));
  });

  const handleSelectorChange = (index: number, field: string, value: any) => {
    const newSelectors = [...formData.selectors];
    newSelectors[index] = { ...newSelectors[index], [field]: value };
    setFormData({ ...formData, selectors: newSelectors });
  };

  const addSelector = () => {
    setFormData({
      ...formData,
      selectors: [...formData.selectors, { field_name: '', selector: '', attribute: 'text', multiple: false }],
    });
  };

  const removeSelector = (index: number) => {
    setFormData({
      ...formData,
      selectors: formData.selectors.filter((_, i) => i !== index),
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const payload = {
        ...formData,
        project_id: parseInt(formData.project_id),
        allowed_domains: formData.allowed_domains.split('\n').filter(Boolean),
        selectors: formData.selectors.filter(s => s.field_name && s.selector),
      };

      await crawlersApi.create(payload);
      toast.success('Crawler created successfully!');
      router.push('/crawlers');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to create crawler');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <Link href="/crawlers" className="p-2 hover:bg-gray-100 rounded-lg">
                <ArrowLeft className="w-5 h-5" />
              </Link>
              <Spider className="w-8 h-8 text-blue-600" />
              <span className="text-xl font-bold">New Crawler</span>
            </div>
          </div>
        </div>
      </header>

      {/* Form */}
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <form onSubmit={handleSubmit} className="space-y-8">
          {/* Basic Info */}
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">Basic Information</h2>
            <div className="grid gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Crawler Name *
                </label>
                <input
                  type="text"
                  className="input"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="Amazon Product Scraper"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Description
                </label>
                <textarea
                  className="input"
                  rows={2}
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  placeholder="What does this crawler extract?"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Project *
                </label>
                <select
                  className="input"
                  value={formData.project_id}
                  onChange={(e) => setFormData({ ...formData, project_id: e.target.value })}
                  required
                >
                  <option value="">Select a project</option>
                  {projects.map((p) => (
                    <option key={p.id} value={p.id}>{p.name}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Crawler Type
                </label>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {crawlerTypes.map((type) => (
                    <button
                      key={type.value}
                      type="button"
                      onClick={() => setFormData({ ...formData, crawler_type: type.value })}
                      className={`p-3 rounded-lg border-2 text-left transition-colors ${
                        formData.crawler_type === type.value
                          ? 'border-blue-500 bg-blue-50'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <div className="font-medium">{type.label}</div>
                      <div className="text-xs text-gray-500">{type.description}</div>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* URLs */}
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">Target URLs</h2>
            <div className="grid gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Start URL *
                </label>
                <input
                  type="url"
                  className="input"
                  value={formData.start_url}
                  onChange={(e) => setFormData({ ...formData, start_url: e.target.value })}
                  placeholder="https://example.com/products"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Allowed Domains (one per line)
                </label>
                <textarea
                  className="input font-mono text-sm"
                  rows={3}
                  value={formData.allowed_domains}
                  onChange={(e) => setFormData({ ...formData, allowed_domains: e.target.value })}
                  placeholder="example.com&#10;www.example.com"
                />
              </div>
            </div>
          </div>

          {/* Selectors */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Data Selectors</h2>
              <button
                type="button"
                onClick={addSelector}
                className="btn btn-secondary text-sm flex items-center gap-1"
              >
                <Plus className="w-4 h-4" />
                Add Field
              </button>
            </div>

            <div className="space-y-4">
              {formData.selectors.map((selector, index) => (
                <div key={index} className="flex gap-3 items-start">
                  <div className="flex-1">
                    <input
                      type="text"
                      className="input"
                      placeholder="Field name"
                      value={selector.field_name}
                      onChange={(e) => handleSelectorChange(index, 'field_name', e.target.value)}
                    />
                  </div>
                  <div className="flex-[2]">
                    <input
                      type="text"
                      className="input font-mono text-sm"
                      placeholder="CSS selector or XPath"
                      value={selector.selector}
                      onChange={(e) => handleSelectorChange(index, 'selector', e.target.value)}
                    />
                  </div>
                  <div className="w-24">
                    <select
                      className="input text-sm"
                      value={selector.attribute}
                      onChange={(e) => handleSelectorChange(index, 'attribute', e.target.value)}
                    >
                      <option value="text">Text</option>
                      <option value="href">Link</option>
                      <option value="src">Image</option>
                      <option value="html">HTML</option>
                    </select>
                  </div>
                  <button
                    type="button"
                    onClick={() => removeSelector(index)}
                    className="p-2 text-red-500 hover:bg-red-50 rounded-lg"
                    disabled={formData.selectors.length === 1}
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          {/* Options */}
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">Crawler Options</h2>
            <div className="grid gap-4 md:grid-cols-2">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Max Pages
                </label>
                <input
                  type="number"
                  className="input"
                  min={1}
                  max={1000}
                  value={formData.max_pages}
                  onChange={(e) => setFormData({ ...formData, max_pages: parseInt(e.target.value) })}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Requests per Second
                </label>
                <input
                  type="number"
                  className="input"
                  min={0.1}
                  max={10}
                  step={0.1}
                  value={formData.requests_per_second}
                  onChange={(e) => setFormData({ ...formData, requests_per_second: parseFloat(e.target.value) })}
                />
              </div>

              <div className="flex items-center gap-3">
                <input
                  type="checkbox"
                  id="render_js"
                  checked={formData.render_javascript}
                  onChange={(e) => setFormData({ ...formData, render_javascript: e.target.checked })}
                  className="w-4 h-4 text-blue-600 rounded"
                />
                <label htmlFor="render_js" className="text-sm text-gray-700">
                  Render JavaScript (slower but more accurate)
                </label>
              </div>

              <div className="flex items-center gap-3">
                <input
                  type="checkbox"
                  id="use_proxy"
                  checked={formData.use_proxy}
                  onChange={(e) => setFormData({ ...formData, use_proxy: e.target.checked })}
                  className="w-4 h-4 text-blue-600 rounded"
                />
                <label htmlFor="use_proxy" className="text-sm text-gray-700">
                  Use Proxy Pool
                </label>
              </div>

              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Wait for Selector (optional)
                </label>
                <input
                  type="text"
                  className="input font-mono text-sm"
                  placeholder=".product-list, #content"
                  value={formData.wait_for_selector}
                  onChange={(e) => setFormData({ ...formData, wait_for_selector: e.target.value })}
                />
              </div>
            </div>
          </div>

          {/* Submit */}
          <div className="flex justify-end gap-3">
            <Link href="/crawlers" className="btn btn-secondary">
              Cancel
            </Link>
            <button
              type="submit"
              disabled={loading}
              className="btn btn-primary flex items-center gap-2"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Creating...
                </>
              ) : (
                <>
                  <Plus className="w-4 h-4" />
                  Create Crawler
                </>
              )}
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}
