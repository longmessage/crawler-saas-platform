'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { Sparkles, Loader2, ArrowLeft, Plus, Check, Copy } from 'lucide-react';
import { projectsApi } from '@/lib/api';
import toast from 'react-hot-toast';

interface Selector {
  field_name: string;
  selector: string;
  attribute: string;
  multiple: boolean;
}

export default function AICrawlerPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [projects, setProjects] = useState<any[]>([]);
  const [selectors, setSelectors] = useState<Selector[]>([]);
  const [crawlerType, setCrawlerType] = useState('generic');
  
  const [formData, setFormData] = useState({
    url: '',
    description: '',
    project_id: '',
    name: '',
  });

  // Load projects
  useState(() => {
    projectsApi.list({ page_size: 100 }).then(res => setProjects(res.data.items));
  });

  const handleGenerate = async () => {
    if (!formData.url || !formData.description) {
      toast.error('Please provide URL and description');
      return;
    }

    setGenerating(true);
    try {
      const response = await fetch(`/api/ai/preview?url=${encodeURIComponent(formData.url)}&description=${encodeURIComponent(formData.description)}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      });
      
      if (!response.ok) throw new Error('Generation failed');
      
      const data = await response.json();
      setSelectors(data.selectors || []);
      setCrawlerType(data.crawler_type || 'generic');
      toast.success('AI generated selectors!');
    } catch (error) {
      toast.error('Failed to generate selectors');
    } finally {
      setGenerating(false);
    }
  };

  const handleCreate = async () => {
    if (!formData.project_id || !formData.name) {
      toast.error('Please select project and enter name');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(
        `/api/ai/generate-and-create?project_id=${formData.project_id}&crawler_name=${encodeURIComponent(formData.name)}`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`
          },
          body: JSON.stringify({
            url: formData.url,
            description: formData.description,
          })
        }
      );

      if (!response.ok) throw new Error('Failed to create');

      toast.success('Crawler created!');
      router.push('/crawlers');
    } catch (error) {
      toast.error('Failed to create crawler');
    } finally {
      setLoading(false);
    }
  };

  const copySelector = (selector: string) => {
    navigator.clipboard.writeText(selector);
    toast.success('Copied!');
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
              <Sparkles className="w-8 h-8 text-purple-600" />
              <span className="text-xl font-bold">AI Crawler Generator</span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid gap-8 lg:grid-cols-2">
          {/* Left: Input Form */}
          <div className="space-y-6">
            <div className="card">
              <h2 className="text-lg font-semibold mb-4">Describe What You Want</h2>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Target URL *
                  </label>
                  <input
                    type="url"
                    className="input"
                    value={formData.url}
                    onChange={(e) => setFormData({ ...formData, url: e.target.value })}
                    placeholder="https://amazon.com/s?k=laptops"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    What to extract? *
                  </label>
                  <textarea
                    className="input"
                    rows={3}
                    value={formData.description}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                    placeholder="Product name, price, rating, reviews, image URL..."
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    Be specific: "Extract product titles, prices, and customer ratings from search results"
                  </p>
                </div>

                <button
                  onClick={handleGenerate}
                  disabled={generating || !formData.url || !formData.description}
                  className="btn w-full flex items-center justify-center gap-2 bg-purple-600 text-white hover:bg-purple-700"
                >
                  {generating ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      AI is analyzing...
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-4 h-4" />
                      Generate Selectors
                    </>
                  )}
                </button>
              </div>
            </div>

            {selectors.length > 0 && (
              <div className="card">
                <h2 className="text-lg font-semibold mb-4">Save Crawler</h2>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Crawler Name *
                    </label>
                    <input
                      type="text"
                      className="input"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      placeholder="My AI Crawler"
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
                    >
                      <option value="">Select project</option>
                      {projects.map((p) => (
                        <option key={p.id} value={p.id}>{p.name}</option>
                      ))}
                    </select>
                  </div>

                  <button
                    onClick={handleCreate}
                    disabled={loading}
                    className="btn w-full flex items-center justify-center gap-2 bg-green-600 text-white hover:bg-green-700"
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
              </div>
            )}
          </div>

          {/* Right: Preview */}
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">Generated Selectors</h2>
            
            {selectors.length === 0 ? (
              <div className="text-center py-12 text-gray-500">
                <Sparkles className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                <p>Enter URL and description, then click Generate</p>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="flex items-center gap-2 text-sm text-gray-500">
                  <span className="badge badge-info">{crawlerType}</span>
                  <span>{selectors.length} fields detected</span>
                </div>

                {selectors.map((selector, index) => (
                  <div key={index} className="p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-medium">{selector.field_name}</span>
                      <button
                        onClick={() => copySelector(selector.selector)}
                        className="p-1 hover:bg-gray-200 rounded"
                      >
                        <Copy className="w-4 h-4 text-gray-500" />
                      </button>
                    </div>
                    <code className="text-sm text-purple-600 bg-white px-2 py-1 rounded block overflow-x-auto">
                      {selector.selector}
                    </code>
                    <div className="flex gap-2 mt-2">
                      <span className="text-xs text-gray-500">
                        attribute: {selector.attribute}
                      </span>
                      {selector.multiple && (
                        <span className="text-xs badge badge-warning">multiple</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
