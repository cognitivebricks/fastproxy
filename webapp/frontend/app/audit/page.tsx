'use client'

import { useEffect, useState } from 'react'
import { RefreshCw, Download, Activity, Clock, User, TrendingUp, AlertCircle } from 'lucide-react'
import { format } from 'date-fns'
import { apiClient } from '@/lib/api'
import Button from '@/components/Button'

interface AuditLog {
  id: number
  timestamp: string
  event_type: string
  client_ip: string
  method?: string
  path?: string
  status_code?: number
  duration_ms?: number
  user_agent?: string
  action?: string
  details?: string
}

interface AuditStats {
  total_requests: number
  total_admin_actions: number
  avg_duration_ms: number
  error_rate: number
}

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLog[]>([])
  const [stats, setStats] = useState<AuditStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<string>('all')
  const [autoRefresh, setAutoRefresh] = useState(false)
  const [page, setPage] = useState(0)
  const pageSize = 50

  const fetchData = async () => {
    try {
      setLoading(true)
      const [logsData, statsData] = await Promise.all([
        apiClient.getAuditLogs(
          pageSize, 
          filter === 'all' ? undefined : filter,
          page * pageSize
        ),
        apiClient.getAuditStats()
      ])
      setLogs(logsData.logs || logsData)
      setStats(statsData.stats || statsData)
    } catch (error) {
      console.error('Error fetching audit data:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [filter, page])

  useEffect(() => {
    if (!autoRefresh) return

    const interval = setInterval(fetchData, 5000)
    return () => clearInterval(interval)
  }, [autoRefresh, filter, page])

  const getStatusColor = (statusCode?: number) => {
    if (!statusCode) return 'bg-gray-100 text-gray-800'
    if (statusCode >= 500) return 'bg-red-100 text-red-800'
    if (statusCode >= 400) return 'bg-yellow-100 text-yellow-800'
    if (statusCode >= 300) return 'bg-blue-100 text-blue-800'
    return 'bg-green-100 text-green-800'
  }

  const getEventTypeIcon = (eventType: string) => {
    switch (eventType) {
      case 'request':
        return <Activity className="h-4 w-4" />
      case 'admin_action':
        return <AlertCircle className="h-4 w-4" />
      default:
        return <Activity className="h-4 w-4" />
    }
  }

  const exportLogs = () => {
    const dataStr = JSON.stringify(logs, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `audit-logs-${Date.now()}.json`
    link.click()
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Audit Logs</h1>
          <p className="text-gray-600 mt-2">Complete audit trail of HTTP requests and admin actions</p>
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
            onClick={fetchData}
            icon={<RefreshCw className="h-4 w-4" />}
            disabled={loading}
          >
            Refresh
          </Button>
          <Button
            variant="secondary"
            onClick={exportLogs}
            icon={<Download className="h-4 w-4" />}
          >
            Export
          </Button>
        </div>
      </div>

      {/* Statistics Cards */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Requests</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">
                  {stats.total_requests?.toLocaleString() || 0}
                </p>
              </div>
              <Activity className="h-8 w-8 text-blue-500" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Admin Actions</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">
                  {stats.total_admin_actions?.toLocaleString() || 0}
                </p>
              </div>
              <AlertCircle className="h-8 w-8 text-purple-500" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Avg Duration</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">
                  {stats.avg_duration_ms?.toFixed(0) || 0}ms
                </p>
              </div>
              <Clock className="h-8 w-8 text-green-500" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Error Rate</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">
                  {((stats.error_rate || 0) * 100).toFixed(1)}%
                </p>
              </div>
              <TrendingUp className={`h-8 w-8 ${
                (stats.error_rate || 0) > 0.05 ? 'text-red-500' : 'text-green-500'
              }`} />
            </div>
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-4">
        <div className="flex items-center gap-4">
          <span className="text-sm font-medium text-gray-700">Filter:</span>
          <div className="flex gap-2">
            {['all', 'request', 'admin_action'].map((type) => (
              <button
                key={type}
                onClick={() => { setFilter(type); setPage(0); }}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  filter === type
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {type === 'all' ? 'All' : type === 'admin_action' ? 'Admin Actions' : 'Requests'}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Logs Table */}
      {loading ? (
        <div className="bg-white rounded-lg shadow p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="text-gray-600 mt-4">Loading audit logs...</p>
        </div>
      ) : logs.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-8 text-center">
          <p className="text-gray-600">No audit logs found for the selected filter.</p>
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Time
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Client IP
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Request
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Duration
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Details
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {logs.map((log) => (
                  <tr key={log.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {format(new Date(log.timestamp), 'MMM d, HH:mm:ss')}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center gap-2">
                        {getEventTypeIcon(log.event_type)}
                        <span className="text-sm text-gray-900">
                          {log.event_type === 'admin_action' ? 'Admin' : 'Request'}
                        </span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      <div className="flex items-center gap-1">
                        <User className="h-3 w-3 text-gray-400" />
                        {log.client_ip}
                      </div>
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-900">
                      {log.event_type === 'request' ? (
                        <div className="flex items-center gap-2">
                          <span className="font-medium text-xs px-2 py-1 bg-gray-100 rounded">
                            {log.method}
                          </span>
                          <span className="truncate max-w-xs" title={log.path}>
                            {log.path}
                          </span>
                        </div>
                      ) : (
                        <div className="flex items-center gap-2">
                          <span className="font-medium text-xs px-2 py-1 bg-purple-100 text-purple-800 rounded">
                            ACTION
                          </span>
                          <span>{log.action}</span>
                        </div>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {log.status_code ? (
                        <span className={`inline-flex px-2 py-1 text-xs font-medium rounded ${getStatusColor(log.status_code)}`}>
                          {log.status_code}
                        </span>
                      ) : (
                        <span className="text-gray-400 text-xs">-</span>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {log.duration_ms ? (
                        <span className={log.duration_ms > 2000 ? 'text-red-600 font-medium' : ''}>
                          {log.duration_ms.toFixed(0)}ms
                        </span>
                      ) : (
                        <span className="text-gray-400">-</span>
                      )}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500 max-w-xs truncate" title={log.details || log.user_agent}>
                      {log.details || log.user_agent || '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="bg-gray-50 px-6 py-4 flex items-center justify-between border-t border-gray-200">
            <div className="text-sm text-gray-700">
              Showing <span className="font-medium">{page * pageSize + 1}</span> to{' '}
              <span className="font-medium">{page * pageSize + logs.length}</span>
            </div>
            <div className="flex gap-2">
              <Button
                variant="secondary"
                onClick={() => setPage(Math.max(0, page - 1))}
                disabled={page === 0}
              >
                Previous
              </Button>
              <Button
                variant="secondary"
                onClick={() => setPage(page + 1)}
                disabled={logs.length < pageSize}
              >
                Next
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
