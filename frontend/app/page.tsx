'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { 
  Spider, 
  Folder, 
  Database, 
  Play, 
  CheckCircle, 
  XCircle,
  Clock,
  BarChart3,
  Settings,
  Plus
} from 'lucide-react';
import { useAuthStore } from '@/lib/store';

// Stats Card Component
function StatsCard({ 
  title, 
  value, 
  icon: Icon, 
  color 
}: { 
  title: string; 
  value: string | number; 
  icon: any; 
  color: string 
}) {
  return (
    <div className="card">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <p className="text-2xl font-bold mt-1">{value}</p>
        </div>
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="w-6 h-6" />
        </div>
      </div>
    </div>
  );
}

// Recent Task Item
function RecentTaskItem({ task }: { task: any }) {
  const statusColors: Record<string, string> = {
    completed: 'badge-success',
    running: 'badge-info',
    pending: 'badge-warning',
    failed: 'badge-error',
    cancelled: 'badge-neutral',
  };

  return (
    <div className="flex items-center justify-between py-3 border-b last:border-0">
      <div className="flex items-center gap-3">
        {task.status === 'completed' ? (
          <CheckCircle className="w-5 h-5 text-green-500" />
        ) : task.status === 'running' ? (
          <Clock className="w-5 h-5 text-blue-500 animate-pulse" />
        ) : task.status === 'failed' ? (
          <XCircle className="w-5 h-5 text-red-500" />
        ) : (
          <Clock className="w-5 h-5 text-gray-400" />
        )}
        <div>
          <p className="font-medium">{task.crawler_name || `Task #${task.id}`}</p>
          <p className="text-sm text-gray-500">
            {new Date(task.created_at).toLocaleString()}
          </p>
        </div>
      </div>
      <span className={`badge ${statusColors[task.status]}`}>
        {task.status}
      </span>
    </div>
  );
}

export default function Dashboard() {
  const { user, isAuthenticated } = useAuthStore();
  const [stats, setStats] = useState({
    totalCrawlers: 0,
    activeTasks: 0,
    totalItems: 0,
    storageUsed: 0,
  });
  const [recentTasks, setRecentTasks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Simulated data - in production, fetch from API
    setStats({
      totalCrawlers: 5,
      activeTasks: 2,
      totalItems: 15420,
      storageUsed: 256,
    });
    setRecentTasks([
      { id: 1, crawler_name: 'Amazon Products', status: 'completed', items_scraped: 1500, created_at: new Date().toISOString() },
      { id: 2, crawler_name: 'News Scraper', status: 'running', items_scraped: 320, created_at: new Date().toISOString() },
      { id: 3, crawler_name: 'Social Media', status: 'pending', created_at: new Date().toISOString() },
    ]);
    setLoading(false);
  }, [isAuthenticated]);

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold mb-4">Please login to continue</h1>
          <Link href="/login" className="btn btn-primary">
            Login
          </Link>
        </div>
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
              <Spider className="w-8 h-8 text-blue-600" />
              <span className="text-xl font-bold">Crawler SaaS</span>
            </div>
            <div className="flex items-center gap-4">
              <Link href="/settings" className="p-2 hover:bg-gray-100 rounded-lg">
                <Settings className="w-5 h-5 text-gray-600" />
              </Link>
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white font-medium">
                  {user?.username?.charAt(0).toUpperCase() || 'U'}
                </div>
                <span className="font-medium">{user?.username}</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-gray-500">Welcome back, {user?.full_name || user?.username}!</p>
        </div>

        {/* Quick Actions */}
        <div className="flex gap-4 mb-8">
          <Link href="/crawlers/new" className="btn btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" />
            New Crawler
          </Link>
          <Link href="/datasets" className="btn btn-secondary flex items-center gap-2">
            <Database className="w-4 h-4" />
            View Data
          </Link>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatsCard 
            title="Total Crawlers" 
            value={stats.totalCrawlers} 
            icon={Spider}
            color="bg-blue-100 text-blue-600"
          />
          <StatsCard 
            title="Active Tasks" 
            value={stats.activeTasks} 
            icon={Play}
            color="bg-green-100 text-green-600"
          />
          <StatsCard 
            title="Items Scraped" 
            value={stats.totalItems.toLocaleString()} 
            icon={Database}
            color="bg-purple-100 text-purple-600"
          />
          <StatsCard 
            title="Storage Used" 
            value={`${stats.storageUsed} MB`} 
            icon={BarChart3}
            color="bg-orange-100 text-orange-600"
          />
        </div>

        {/* Recent Tasks */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">Recent Tasks</h2>
            <Link href="/tasks" className="text-sm text-blue-600 hover:underline">
              View all
            </Link>
          </div>
          
          {loading ? (
            <div className="text-center py-8 text-gray-500">Loading...</div>
          ) : recentTasks.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No tasks yet. Create your first crawler to get started!
            </div>
          ) : (
            <div>
              {recentTasks.map((task) => (
                <RecentTaskItem key={task.id} task={task} />
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
