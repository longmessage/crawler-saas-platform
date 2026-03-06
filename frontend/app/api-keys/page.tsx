'use client';

import { useState, useEffect } from 'react';
import { Key, Plus, Trash2, Copy, Check, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';

interface APIKey {
  id: number;
  name: string;
  key: string;
  rate_limit: number;
  is_active: boolean;
  last_used: string | null;
  created_at: string;
}

export default function APIKeysPage() {
  const [keys, setKeys] = useState<APIKey[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [newKeyName, setNewKeyName] = useState('');
  const [newKeyRateLimit, setNewKeyRateLimit] = useState(60);

  useEffect(() => {
    fetchKeys();
  }, []);

  const fetchKeys = async () => {
    try {
      const token = localStorage.getItem('access_token');
      const res = await fetch('http://192.168.100.90:8000/api/api-keys', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setKeys(data.items || []);
      }
    } catch (error) {
      console.error('Failed to fetch keys');
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async () => {
    if (!newKeyName.trim()) {
      toast.error('请输入名称');
      return;
    }

    try {
      const token = localStorage.getItem('access_token');
      const res = await fetch('http://192.168.100.90:8000/api/api-keys', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}` 
        },
        body: JSON.stringify({ name: newKeyName, rate_limit: newKeyRateLimit })
      });

      if (res.ok) {
        const data = await res.json();
        setKeys([...keys, data]);
        setShowCreate(false);
        setNewKeyName('');
        toast.success('API Key 创建成功！');
        // 显示完整密钥（只显示一次）
        alert(`API Key: ${data.key}\n请妥善保存，此密钥不会再显示！`);
      } else {
        toast.error('创建失败');
      }
    } catch (error) {
      toast.error('创建失败');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('确定要删除这个 API Key 吗？')) return;

    try {
      const token = localStorage.getItem('access_token');
      const res = await fetch(`http://192.168.100.90:8000/api/api-keys/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (res.ok) {
        setKeys(keys.filter(k => k.id !== id));
        toast.success('删除成功');
      }
    } catch (error) {
      toast.error('删除失败');
    }
  };

  const copyKey = (key: string) => {
    navigator.clipboard.writeText(key);
    toast.success('已复制到剪贴板');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="max-w-4xl mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center gap-2">
            <Key className="w-6 h-6 text-blue-600" />
            <h1 className="text-xl font-bold">API Keys</h1>
          </div>
          <button
            onClick={() => setShowCreate(true)}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            <Plus className="w-4 h-4" />
            创建 Key
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-8">
        {/* Info */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-blue-600 mt-0.5" />
            <div>
              <h3 className="font-medium text-blue-900">API 访问</h3>
              <p className="text-sm text-blue-700 mt-1">
                使用 API Key 访问爬虫服务，格式：<code className="bg-white px-2 py-0.5 rounded">Authorization: Bearer YOUR_API_KEY</code>
              </p>
            </div>
          </div>
        </div>

        {/* Create Form */}
        {showCreate && (
          <div className="bg-white rounded-lg p-6 mb-6 shadow-sm border">
            <h2 className="font-semibold mb-4">创建新的 API Key</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">名称</label>
                <input
                  type="text"
                  className="w-full px-3 py-2 border rounded-lg"
                  placeholder="My API Key"
                  value={newKeyName}
                  onChange={(e) => setNewKeyName(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">速率限制 (请求/分钟)</label>
                <input
                  type="number"
                  className="w-full px-3 py-2 border rounded-lg"
                  value={newKeyRateLimit}
                  onChange={(e) => setNewKeyRateLimit(parseInt(e.target.value))}
                />
              </div>
              <div className="flex gap-3">
                <button
                  onClick={handleCreate}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  创建
                </button>
                <button
                  onClick={() => setShowCreate(false)}
                  className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300"
                >
                  取消
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Keys List */}
        <div className="bg-white rounded-lg shadow-sm border">
          {loading ? (
            <div className="p-8 text-center text-gray-500">加载中...</div>
          ) : keys.length === 0 ? (
            <div className="p-8 text-center text-gray-500">
              <Key className="w-12 h-12 mx-auto mb-4 text-gray-300" />
              <p>暂无 API Keys</p>
              <p className="text-sm mt-1">点击上方按钮创建</p>
            </div>
          ) : (
            <table className="w-full">
              <thead className="bg-gray-50 border-b">
                <tr>
                  <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">名称</th>
                  <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">Key</th>
                  <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">速率限制</th>
                  <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">状态</th>
                  <th className="text-right px-6 py-3 text-sm font-medium text-gray-500">操作</th>
                </tr>
              </thead>
              <tbody>
                {keys.map((key) => (
                  <tr key={key.id} className="border-b last:border-0">
                    <td className="px-6 py-4 font-medium">{key.name}</td>
                    <td className="px-6 py-4">
                      <code className="text-sm bg-gray-100 px-2 py-1 rounded">
                        {key.key.substring(0, 20)}...
                      </code>
                      <button
                        onClick={() => copyKey(key.key)}
                        className="ml-2 p-1 hover:bg-gray-200 rounded"
                      >
                        <Copy className="w-4 h-4 text-gray-500" />
                      </button>
                    </td>
                    <td className="px-6 py-4 text-gray-600">{key.rate_limit}/min</td>
                    <td className="px-6 py-4">
                      <span className={`px-2 py-1 rounded-full text-xs ${
                        key.is_active 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-gray-100 text-gray-800'
                      }`}>
                        {key.is_active ? '启用' : '禁用'}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-right">
                      <button
                        onClick={() => handleDelete(key.id)}
                        className="p-2 text-red-500 hover:bg-red-50 rounded"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </main>
    </div>
  );
}
