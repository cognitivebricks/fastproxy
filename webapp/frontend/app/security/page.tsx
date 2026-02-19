'use client'

import { useEffect, useState } from 'react'
import { RefreshCw, Shield, AlertTriangle, CheckCircle, XCircle, Activity } from 'lucide-react'
import { apiClient } from '@/lib/api'
import Button from '@/components/Button'

interface WAFStats {
  requests_checked: number
  attacks_blocked: number
  attacks_logged: number
  sql_injection_attempts: number
  xss_attempts: number
  block_rate: number
}

interface WAFRule {
  name: string
  type: string
  enabled: boolean
  severity: string
  action: string
  patterns_count: number
}

interface WAFRulesResponse {
  rules: WAFRule[]
}

export default function SecurityPage() {
  const [stats, setStats] = useState<WAFStats | null>(null)
  const [rules, setRules] = useState<WAFRule[]>([])
  const [loading, setLoading] = useState(true)
  const [autoRefresh, setAutoRefresh] = useState(false)

  const fetchData = async () => {
    try {
      setLoading(true)
      const [statsData, rulesData] = await Promise.all([
        apiClient.getWafStats(),
        apiClient.getWafRules()
      ])
      setStats(statsData.stats || statsData)
      setRules((rulesData as WAFRulesResponse).rules || [])
    } catch (error) {
      console.error('Error fetching WAF data:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  useEffect(() => {
    if (!autoRefresh) return

    const interval = setInterval(fetchData, 5000)
    return () => clearInterval(interval)
  }, [autoRefresh])

  const blockRate = stats ? (stats.block_rate * 100).toFixed(1) : '0.0'

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical':
        return 'bg-red-100 text-red-800 border-red-200'
      case 'high':
        return 'bg-orange-100 text-orange-800 border-orange-200'
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'low':
        return 'bg-blue-100 text-blue-800 border-blue-200'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Security Dashboard (WAF)</h1>
          <p className="text-gray-600 mt-2">Web Application Firewall monitoring and rule management</p>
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
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-lg shadow p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="text-gray-600 mt-4">Loading security data...</p>
        </div>
      ) : (
        <>
          {/* Security Status Banner */}
          <div className={`p-6 rounded-lg border ${
            parseFloat(blockRate) === 0 
              ? 'bg-green-50 border-green-200' 
              : parseFloat(blockRate) < 5
              ? 'bg-yellow-50 border-yellow-200'
              : 'bg-red-50 border-red-200'
          }`}>
            <div className="flex items-center gap-4">
              <div className={`p-3 rounded-full ${
                parseFloat(blockRate) === 0 
                  ? 'bg-green-100' 
                  : parseFloat(blockRate) < 5
                  ? 'bg-yellow-100'
                  : 'bg-red-100'
              }`}>
                <Shield className={`h-8 w-8 ${
                  parseFloat(blockRate) === 0 
                    ? 'text-green-600' 
                    : parseFloat(blockRate) < 5
                    ? 'text-yellow-600'
                    : 'text-red-600'
                }`} />
              </div>
              <div className="flex-1">
                <h2 className="text-lg font-semibold text-gray-900">
                  {parseFloat(blockRate) === 0 
                    ? '✅ No Active Threats' 
                    : parseFloat(blockRate) < 5
                    ? '⚠️ Low Threat Level'
                    : '🚨 Active Threats Detected'}
                </h2>
                <p className="text-sm text-gray-600 mt-1">
                  {parseFloat(blockRate) === 0 
                    ? 'All requests are clean. WAF is actively monitoring.' 
                    : `${stats?.attacks_blocked || 0} attacks blocked out of ${stats?.requests_checked || 0} requests checked`}
                </p>
              </div>
              <div className="text-right">
                <p className="text-3xl font-bold text-gray-900">{blockRate}%</p>
                <p className="text-sm text-gray-600">Block Rate</p>
              </div>
            </div>
          </div>

          {/* Attack Statistics */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">Requests Checked</h3>
                <Activity className="h-5 w-5 text-blue-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.requests_checked?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Total requests analyzed
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">Attacks Blocked</h3>
                <XCircle className="h-5 w-5 text-red-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.attacks_blocked?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Malicious requests stopped
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">SQL Injection</h3>
                <AlertTriangle className="h-5 w-5 text-orange-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.sql_injection_attempts?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                SQLi attempts detected
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-600">XSS Attacks</h3>
                <AlertTriangle className="h-5 w-5 text-purple-500" />
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {stats?.xss_attempts?.toLocaleString() || 0}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                XSS attempts detected
              </p>
            </div>
          </div>

          {/* Active WAF Rules */}
          <div className="bg-white rounded-lg shadow">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-lg font-semibold text-gray-900">Active WAF Rules</h2>
              <p className="text-sm text-gray-600 mt-1">Currently loaded and monitoring</p>
            </div>
            
            {rules.length === 0 ? (
              <div className="p-8 text-center">
                <Shield className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600">No WAF rules configured</p>
                <p className="text-sm text-gray-500 mt-2">
                  Enable WAF rules in Configuration → waf section
                </p>
              </div>
            ) : (
              <div className="divide-y divide-gray-200">
                {rules.map((rule, index) => (
                  <div key={index} className="p-6 hover:bg-gray-50">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-3 mb-2">
                          <h3 className="text-base font-semibold text-gray-900">{rule.name}</h3>
                          {rule.enabled ? (
                            <CheckCircle className="h-5 w-5 text-green-500" />
                          ) : (
                            <XCircle className="h-5 w-5 text-gray-400" />
                          )}
                          <span className={`inline-flex px-2 py-1 text-xs font-medium rounded border ${getSeverityColor(rule.severity)}`}>
                            {rule.severity.toUpperCase()}
                          </span>
                          <span className="inline-flex px-2 py-1 text-xs font-medium rounded bg-gray-100 text-gray-800">
                            {rule.action.toUpperCase()}
                          </span>
                        </div>
                        <p className="text-sm text-gray-600">
                          Type: <span className="font-medium">{rule.type}</span> • 
                          Patterns: <span className="font-medium">{rule.patterns_count}</span>
                        </p>
                      </div>
                      <div className="ml-4">
                        {rule.enabled ? (
                          <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800">
                            Active
                          </span>
                        ) : (
                          <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-gray-100 text-gray-800">
                            Disabled
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Configuration Guide */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
            <div className="flex items-start gap-3">
              <Shield className="h-6 w-6 text-blue-600 mt-0.5" />
              <div>
                <h3 className="text-sm font-semibold text-blue-900 mb-2">WAF Configuration</h3>
                <p className="text-sm text-blue-800 mb-3">
                  Web Application Firewall is {stats && stats.requests_checked > 0 ? '✅ active' : '❌ inactive'}. 
                  {stats && stats.attacks_blocked > 0 && ` Protecting your application by blocking ${stats.attacks_blocked} attacks.`}
                </p>
                <div className="text-sm text-blue-800">
                  <p className="font-medium mb-1">To configure WAF settings:</p>
                  <ol className="list-decimal list-inside space-y-1">
                    <li>Go to Configuration page</li>
                    <li>Find the "waf" section</li>
                    <li>Enable/disable rules, set mode (block/log/off), configure whitelist</li>
                    <li>Save and reload configuration</li>
                  </ol>
                </div>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
