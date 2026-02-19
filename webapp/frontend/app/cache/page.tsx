'use client'

import { useEffect, useState } from 'react'
import { RefreshCw, Trash2, TrendingUp, Database, Zap, Archive, Activity } from 'lucide-react'
import { apiClient } from '@/lib/api'
import Button from '@/components/Button'

interface CacheStats {
  hits: number
  misses: number
  bypasses: number
  size: number
  evictions: number
  hit_rate: number
  total_requests: number
}

export default function CachePage() {
  const [stats, setStats] = useState<CacheStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [clearing, setClearing] = useState(false)
  const [autoRefresh, setAutoRefresh] = useState(false)
  const [lastCleared, setLastCleared] = useState<Date | null>(null)

  const fetchStats = async () => {
    try {
      setLoading(true)
      const data = await apiClient.getCacheStats()
      setStats(data.stats || data)
    } catch (error) {
      console.error('Error fetching cache stats:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchStats()
  }, [])

  useEffect(() => {
    if (!autoRefresh) return

    const interval = setInterval(fetchStats, 5000)
    return () => clearInterval(interval)
  }, [autoRefresh])

  const handleClearCache = async () => {
    if (!confirm('Are you sure you want to clear the entire cache? This will affect performance temporarily.')) {
      return
    }

    try {
      setClearing(true)
      await apiClient.clearCache()
      setLastCleared(new Date())
      await fetchStats()
      alert('Cache cleared successfully!')
    } catch (error) {
      console.error('Error clearing cache:', error)
      alert('Failed to clear cache')
    } finally {
      setClearing(false)
    }
  }

  const hitRate = stats ? (stats.hit_rate * 100).toFixed(1) : '0.0'

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Cache Dashboard</h1>
          <p className="text-gray-600 mt-2">Monitor caching performance and manage cached content</p>
        </div>
        <div className="flex gap-3">
          <label className="flex items-center gap-2 text-sm text-gray-700">
            <input
              type="checkbox"
              checked={autoRefresh}
              onChange={(e) => setAutoRefresh(e.target.checked)}
              className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
            />
            Auto-refresh
          </label>
          <Button
            variant="secondary"
            onClick={fetchStats}
            icon={<RefreshCw className="h-4 w-4" />}
            disabled={loading}
          >
            Refresh
          </Button>
          <Button
            variant="danger"
            onClick={handleClearCache}
            icon={<Trash2 className="h-4 w-4" />}
            disabled={clearing}
          >
            {clearing ? 'Clearing...' : 'Clear Cache'}
          </Button>
        </div>
      </div>

      {lastCleared && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-3">
          <p className="text-sm text-green-800">
            ✅ Cache cleared successfully at {lastCleared.toLocaleTimeString()}
          </p>
        </div>
      )}

      {loading ? (
        <div className="bg-white rounded-lg shadow p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="text-gray-600 mt-4">Loading cache statistics...</p>
        </div>
      ) : (
        <>
          {/* Hit Rate Card */}
          <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-lg shadow-lg p-8 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-100 text-sm font-medium">Cache Hit Rate</p>
                <p className="text-5xl font-bold mt-2">{hitRate}%</p>
                <p className="text-blue-100 text-sm mt-2">
                  Higher is better - indicates effective caching
                </p>
              </div>
              <Zap className="h-20 w-20 text-blue-300 opacity-50" />
            </div>
          </div>

          {/* Statistics Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">Cache Hits</h3>
                <TrendingUp className="h-5 w-5 text-green-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.hits?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Requests served from cache
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">Cache Misses</h3>
                <TrendingUp className="h-5 w-5 text-yellow-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.misses?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Requests forwarded to backend
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">Cache Bypasses</h3>
                <TrendingUp className="h-5 w-5 text-blue-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.bypasses?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Non-cacheable requests
              </p>
            </div>
          </div>

          {/* Additional Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">Cache Size</h3>
                <Database className="h-5 w-5 text-purple-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.size?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Cached items in memory
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">Evictions</h3>
                <Archive className="h-5 w-5 text-orange-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.evictions?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Items removed (LRU policy)
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">Total Requests</h3>
                <Activity className="h-5 w-5 text-gray-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.total_requests?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Hits + Misses + Bypasses
              </p>
            </div>
          </div>

          {/* Performance Analysis */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Performance Analysis</h2>
            
            <div className="space-y-4">
              <div>
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-gray-600">Cache Hit Rate</span>
                  <span className="font-medium text-gray-900">{hitRate}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      parseFloat(hitRate) >= 80 ? 'bg-green-500' :
                      parseFloat(hitRate) >= 50 ? 'bg-yellow-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${hitRate}%` }}
                  ></div>
                </div>
                <p className="text-xs text-gray-500 mt-1">
                  {parseFloat(hitRate) >= 80 ? '✅ Excellent' :
                   parseFloat(hitRate) >= 50 ? '⚠️ Good' : '❌ Needs improvement'}
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-4 border-t border-gray-200">
                <div>
                  <p className="text-sm font-medium text-gray-700 mb-2">💡 Optimization Tips:</p>
                  <ul className="text-sm text-gray-600 space-y-1">
                    <li>• {parseFloat(hitRate) < 50 ? 'Low hit rate - consider increasing cache TTL' : 'Hit rate is good'}</li>
                    <li>• {stats && stats.evictions > stats.size * 0.5 ? 'High evictions - consider increasing max_size' : 'Eviction rate is healthy'}</li>
                    <li>• {stats && stats.bypasses > stats.total_requests * 0.3 ? 'Many bypasses - review cacheable methods' : 'Bypass rate is normal'}</li>
                  </ul>
                </div>
                <div>
                  <p className="text-sm font-medium text-gray-700 mb-2">📊 Cache Efficiency:</p>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Hit Ratio:</span>
                      <span className="font-medium">{stats?.hits || 0} / {stats?.total_requests || 0}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Miss Ratio:</span>
                      <span className="font-medium">{stats?.misses || 0} / {stats?.total_requests || 0}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Bypass Ratio:</span>
                      <span className="font-medium">{stats?.bypasses || 0} / {stats?.total_requests || 0}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
