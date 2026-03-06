'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { 
  Database, 
  Download, 
  Trash2, 
  Eye, 
  Search,
  Filter,
  FileJson,
  FileText,
  Loader2
} from 'lucide-react';
import { datasetsApi, crawlersApi } from '@/lib/api';
import toast from 'react-hot-toast';
import { format } from 'date-fns';

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [filterCrawler, setFilterCrawler] = useState('');
  const [crawlers, setCrawlers] = useState<any[]>([]);
  const [viewModal, setViewModal] = useState<any>(null);
  const [viewData, setViewData] = useState<any[]>([]);
  const [viewLoading, setViewLoading] = useState(false);

  useEffect(() => {
    fetchDatasets();
    fetchCrawlers();
  }, []);

  const fetchDatasets = async () => {
    try {
      const response = await datasetsApi.list();
      setDatasets(response.data.items);
    } catch (error) {
      toast.error('Failed to load datasets');
    } finally {
      setLoading(false);
    }
  };

  const fetchCrawlers = async () => {
    try {
      const response = await crawlersApi.list({ page_size: 100 });
      setCrawlers(response.data.items);
    } catch (error) {
      console.error('Failed to load crawlers');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this dataset?')) return;
    
    try {
      await datasetsApi.delete(id);
      setDatasets(datasets.filter(d => d.id !== id));
      toast.success('Dataset deleted');
    } catch (error) {
      toast.error('Failed to delete dataset');
    }
  };

  const handleView = async (dataset: any) => {
    setViewModal(dataset);
    setViewLoading(true);
    try {
      const response = await datasetsApi.data(dataset.id);
      setViewData(response.data.data || []);
    } catch (error) {
      toast.error('Failed to load data');
    } finally {
      setViewLoading(false);
    }
  };

  const handleDownload = async (dataset: any, format: string) => {
    try {
      const response = await datasetsApi.download(dataset.id, format);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${dataset.name}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Download started');
    } catch (error) {
      toast.error('Failed to download');
    }
  };

  const getCrawlerName = (crawlerId: number) => {
    const crawler = crawlers.find(c => c.id === crawlerId);
    return crawler?.name || `Crawler #${crawlerId}`;
  };

  const filteredDatasets = datasets.filter(d => {
    const matchesSearch = d.name.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCrawler = !filterCrawler || d.crawler_id === parseInt(filterCrawler);
    return matchesSearch && matchesCrawler;
  });

  const formatFileSize = (mb: number) => {
    if (mb < 1) return `${(mb * 1024).toFixed(0)} KB`;
    return `${mb.toFixed(1)} MB`;
  };

  const getFormatIcon = (format: string) => {
    switch (format) {
      case 'json': return <FileJson className="w-4 h-4" />;
      case 'csv': return <FileText className="w-4 h-4" />;
      default: return <Database className="w-4 h-4" />;
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <Link href="/" className="flex items-center gap-2">
                <Database className="w-8 h-8 text-blue-600" />
                <span className="text-xl font-bold">Datasets</span>
              </Link>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Filters */}
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search datasets..."
              className="input pl-10"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          <div className="flex items-center gap-2">
            <Filter className="w-5 h-5 text-gray-400" />
            <select
              className="input w-48"
              value={filterCrawler}
              onChange={(e) => setFilterCrawler(e.target.value)}
            >
              <option value="">All Crawlers</option>
              {crawlers.map(c => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Datasets List */}
        {filteredDatasets.length === 0 ? (
          <div className="card text-center py-12">
            <Database className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium mb-2">No datasets yet</h3>
            <p className="text-gray-500 mb-4">Run a crawler to generate data</p>
            <Link href="/crawlers" className="btn btn-primary">
              Go to Crawlers
            </Link>
          </div>
        ) : (
          <div className="card">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Name</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Crawler</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Rows</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Size</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Format</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Date</th>
                  <th className="text-right py-3 px-4 font-medium text-gray-500">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredDatasets.map((dataset) => (
                  <tr key={dataset.id} className="border-b last:border-0 hover:bg-gray-50">
                    <td className="py-3 px-4">
                      <div className="font-medium">{dataset.name}</div>
                      {dataset.description && (
                        <div className="text-sm text-gray-500">{dataset.description}</div>
                      )}
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-600">
                      {getCrawlerName(dataset.crawler_id)}
                    </td>
                    <td className="py-3 px-4">
                      {dataset.row_count?.toLocaleString() || 0}
                    </td>
                    <td className="py-3 px-4 text-sm">
                      {formatFileSize(dataset.file_size_mb || 0)}
                    </td>
                    <td className="py-3 px-4">
                      <span className="flex items-center gap-1 text-sm">
                        {getFormatIcon(dataset.format)}
                        {dataset.format?.toUpperCase()}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-500">
                      {dataset.created_at ? format(new Date(dataset.created_at), 'MMM d, yyyy') : '-'}
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex items-center justify-end gap-2">
                        <button
                          onClick={() => handleView(dataset)}
                          className="p-2 hover:bg-gray-100 rounded-lg"
                          title="View Data"
                        >
                          <Eye className="w-4 h-4 text-gray-600" />
                        </button>
                        <div className="relative group">
                          <button
                            className="p-2 hover:bg-gray-100 rounded-lg"
                            title="Download"
                          >
                            <Download className="w-4 h-4 text-gray-600" />
                          </button>
                          <div className="absolute right-0 top-full mt-1 bg-white border rounded-lg shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all z-10">
                            <button
                              onClick={() => handleDownload(dataset, 'json')}
                              className="block w-full text-left px-4 py-2 text-sm hover:bg-gray-100"
                            >
                              Download JSON
                            </button>
                            <button
                              onClick={() => handleDownload(dataset, 'csv')}
                              className="block w-full text-left px-4 py-2 text-sm hover:bg-gray-100"
                            >
                              Download CSV
                            </button>
                            <button
                              onClick={() => handleDownload(dataset, 'jsonl')}
                              className="block w-full text-left px-4 py-2 text-sm hover:bg-gray-100"
                            >
                              Download JSONL
                            </button>
                          </div>
                        </div>
                        <button
                          onClick={() => handleDelete(dataset.id)}
                          className="p-2 hover:bg-red-50 rounded-lg"
                          title="Delete"
                        >
                          <Trash2 className="w-4 h-4 text-red-500" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* View Modal */}
        {viewModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-xl max-w-4xl w-full max-h-[80vh] overflow-hidden flex flex-col">
              <div className="flex items-center justify-between p-4 border-b">
                <div>
                  <h3 className="text-lg font-semibold">{viewModal.name}</h3>
                  <p className="text-sm text-gray-500">
                    {viewData.length.toLocaleString()} items
                  </p>
                </div>
                <button
                  onClick={() => setViewModal(null)}
                  className="p-2 hover:bg-gray-100 rounded-lg"
                >
                  ×
                </button>
              </div>
              
              <div className="flex-1 overflow-auto p-4">
                {viewLoading ? (
                  <div className="flex items-center justify-center py-12">
                    <Loader2 className="w-6 h-6 animate-spin text-blue-600" />
                  </div>
                ) : viewData.length === 0 ? (
                  <div className="text-center py-12 text-gray-500">No data</div>
                ) : (
                  <pre className="text-sm bg-gray-50 p-4 rounded-lg overflow-x-auto">
                    {JSON.stringify(viewData, null, 2)}
                  </pre>
                )}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
