'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { 
  Spider, 
  Plus, 
  Play, 
  Pencil, 
  Trash2, 
  MoreVertical,
  Clock,
  CheckCircle,
  XCircle,
  AlertCircle
} from 'lucide-react';
import { crawlersApi } from '@/lib/api';
import toast from 'react-hot-toast';

const statusConfig: Record<string, { color: string; icon: any; label: string }> = {
  active: { color: 'badge-success', icon: CheckCircle, label: 'Active' },
  inactive: { color: 'badge-neutral', icon: XCircle, label: 'Inactive' },
};

export default function CrawlersPage() {
  const [crawlers, setCrawlers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [deleteModal, setDeleteModal] = useState<number | null>(null);

  useEffect(() => {
    fetchCrawlers();
  }, []);

  const fetchCrawlers = async () => {
    try {
      const response = await crawlersApi.list();
      setCrawlers(response.data.items);
    } catch (error) {
      toast.error('Failed to load crawlers');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await crawlersApi.delete(id);
      setCrawlers(crawlers.filter(c => c.id !== id));
      toast.success('Crawler deleted');
    } catch (error) {
      toast.error('Failed to delete crawler');
    }
    setDeleteModal(null);
  };

  const handleRun = async (id: number) => {
    try {
      const response = await crawlersApi.run(id);
      toast.success(`Task started: ${response.data.task_id}`);
    } catch (error) {
      toast.error('Failed to start crawler');
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <Link href="/" className="flex items-center gap-2">
                <Spider className="w-8 h-8 text-blue-600" />
                <span className="text-xl font-bold">Crawler SaaS</span>
              </Link>
            </div>
            <Link href="/crawlers/new" className="btn btn-primary flex items-center gap-2">
              <Plus className="w-4 h-4" />
              New Crawler
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <h1 className="text-2xl font-bold">Crawlers</h1>
          <p className="text-gray-500">Manage your web crawlers</p>
        </div>

        {loading ? (
          <div className="text-center py-12 text-gray-500">Loading...</div>
        ) : crawlers.length === 0 ? (
          <div className="card text-center py-12">
            <Spider className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium mb-2">No crawlers yet</h3>
            <p className="text-gray-500 mb-4">Create your first crawler to start scraping data</p>
            <Link href="/crawlers/new" className="btn btn-primary">
              Create Crawler
            </Link>
          </div>
        ) : (
          <div className="grid gap-4">
            {crawlers.map((crawler) => {
              const status = statusConfig[crawler.is_active ? 'active' : 'inactive'];
              const StatusIcon = status.icon;

              return (
                <div key={crawler.id} className="card">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-3">
                        <h3 className="text-lg font-semibold">{crawler.name}</h3>
                        <span className={`badge ${status.color}`}>
                          <StatusIcon className="w-3 h-3 mr-1" />
                          {status.label}
                        </span>
                        {crawler.ai_generated && (
                          <span className="badge badge-info">AI Generated</span>
                        )}
                      </div>
                      <p className="text-sm text-gray-500 mt-1">{crawler.start_url}</p>
                      <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
                        <span className="flex items-center gap-1">
                          <Clock className="w-4 h-4" />
                          {crawler.total_runs} runs
                        </span>
                        <span>{crawler.total_items.toLocaleString()} items</span>
                        <span>{crawler.crawler_type}</span>
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      <button
                        onClick={() => handleRun(crawler.id)}
                        className="btn btn-secondary flex items-center gap-1"
                        disabled={!crawler.is_active}
                      >
                        <Play className="w-4 h-4" />
                        Run
                      </button>
                      <Link
                        href={`/crawlers/${crawler.id}/edit`}
                        className="p-2 hover:bg-gray-100 rounded-lg"
                      >
                        <Pencil className="w-4 h-4 text-gray-600" />
                      </Link>
                      <button
                        onClick={() => setDeleteModal(crawler.id)}
                        className="p-2 hover:bg-red-50 rounded-lg"
                      >
                        <Trash2 className="w-4 h-4 text-red-500" />
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {/* Delete Modal */}
        {deleteModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-xl p-6 max-w-md w-full mx-4">
              <h3 className="text-lg font-semibold mb-2">Delete Crawler?</h3>
              <p className="text-gray-500 mb-4">
                This action cannot be undone. All tasks and data associated with this crawler will be deleted.
              </p>
              <div className="flex justify-end gap-3">
                <button
                  onClick={() => setDeleteModal(null)}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
                <button
                  onClick={() => handleDelete(deleteModal)}
                  className="btn btn-danger"
                >
                  Delete
                </button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
