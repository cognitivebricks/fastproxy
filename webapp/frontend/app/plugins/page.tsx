'use client'

import { useState, useEffect } from 'react'
import { api } from '@/lib/api'
import { 
  Plug, 
  RefreshCw, 
  Power, 
  PowerOff, 
  CheckCircle, 
  XCircle, 
  AlertCircle,
  Package,
  Settings,
  Info
} from 'lucide-react'
import Button from '@/components/Button'

interface Plugin {
  name: string
  version: string
  description: string
  author: string
  license: string
  homepage?: string
  dependencies: string[]
  enabled: boolean
  initialized: boolean
  config?: Record<string, any>
}

export default function PluginsPage() {
  const [plugins, setPlugins] = useState<Plugin[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [pluginSystemEnabled, setPluginSystemEnabled] = useState(false)
  const [actionLoading, setActionLoading] = useState<string | null>(null)
  const [successMessage, setSuccessMessage] = useState<string | null>(null)

  useEffect(() => {
    loadPlugins()
  }, [])

  const loadPlugins = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await api.getPlugins()
      
      if (data.enabled === false) {
        setPluginSystemEnabled(false)
        setPlugins([])
      } else {
        setPluginSystemEnabled(true)
        setPlugins(data.plugins || [])
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load plugins')
      setPluginSystemEnabled(false)
    } finally {
      setLoading(false)
    }
  }

  const handleEnablePlugin = async (pluginName: string) => {
    try {
      setActionLoading(pluginName)
      await api.enablePlugin(pluginName)
      setSuccessMessage(`Plugin "${pluginName}" enabled successfully`)
      setTimeout(() => setSuccessMessage(null), 3000)
      await loadPlugins()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to enable plugin')
    } finally {
      setActionLoading(null)
    }
  }

  const handleDisablePlugin = async (pluginName: string) => {
    try {
      setActionLoading(pluginName)
      await api.disablePlugin(pluginName)
      setSuccessMessage(`Plugin "${pluginName}" disabled successfully`)
      setTimeout(() => setSuccessMessage(null), 3000)
      await loadPlugins()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to disable plugin')
    } finally {
      setActionLoading(null)
    }
  }

  const handleReloadPlugin = async (pluginName: string) => {
    try {
      setActionLoading(pluginName)
      await api.reloadPlugin(pluginName)
      setSuccessMessage(`Plugin "${pluginName}" reloaded successfully`)
      setTimeout(() => setSuccessMessage(null), 3000)
      await loadPlugins()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to reload plugin')
    } finally {
      setActionLoading(null)
    }
  }

  const getStatusBadge = (plugin: Plugin) => {
    if (!plugin.enabled) {
      return (
        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
          <XCircle className="w-3 h-3 mr-1" />
          Disabled
        </span>
      )
    }
    
    if (plugin.initialized) {
      return (
        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
          <CheckCircle className="w-3 h-3 mr-1" />
          Active
        </span>
      )
    }
    
    return (
      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
        <AlertCircle className="w-3 h-3 mr-1" />
        Loaded
      </span>
    )
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="w-8 h-8 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">Loading plugins...</p>
        </div>
      </div>
    )
  }

  if (!pluginSystemEnabled) {
    return (
      <div className="p-8">
        <div className="max-w-4xl mx-auto">
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
            <div className="flex items-start">
              <AlertCircle className="w-6 h-6 text-yellow-600 mt-0.5 mr-3" />
              <div>
                <h3 className="text-lg font-semibold text-yellow-900 mb-2">
                  Plugin System Disabled
                </h3>
                <p className="text-yellow-800 mb-4">
                  The plugin system is currently disabled. To enable it, update your config.yaml:
                </p>
                <pre className="bg-yellow-100 border border-yellow-300 rounded p-3 text-sm overflow-x-auto">
                  {`plugins:\n  enabled: true\n  directory: "plugins"\n  auto_discover: true`}
                </pre>
                <p className="text-yellow-800 mt-4">
                  After updating the configuration, restart FastProxy for the changes to take effect.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="p-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-2">
              <Plug className="w-8 h-8" />
              Plugin System
            </h1>
            <p className="text-gray-600 mt-1">
              Manage and configure FastProxy plugins
            </p>
          </div>
          
          <Button onClick={loadPlugins} variant="secondary">
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </Button>
        </div>

        {successMessage && (
          <div className="mb-6 bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-center">
              <CheckCircle className="w-5 h-5 text-green-600 mr-3" />
              <p className="text-green-800">{successMessage}</p>
            </div>
          </div>
        )}

        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="flex items-center">
              <XCircle className="w-5 h-5 text-red-600 mr-3" />
              <p className="text-red-800">{error}</p>
            </div>
          </div>
        )}

        {plugins.length === 0 ? (
          <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
            <Package className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              No Plugins Installed
            </h3>
            <p className="text-gray-600 mb-4">
              Get started by adding plugins to the plugins/ directory
            </p>
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 max-w-2xl mx-auto text-left">
              <p className="text-sm text-gray-700 mb-2">
                <strong>To add a plugin:</strong>
              </p>
              <ol className="text-sm text-gray-600 space-y-1 list-decimal list-inside">
                <li>Create a Python file in the plugins/ directory</li>
                <li>Implement the appropriate plugin interface (BasePlugin)</li>
                <li>Restart FastProxy to auto-discover new plugins</li>
              </ol>
            </div>
          </div>
        ) : (
          <div className="grid gap-6">
            {plugins.map((plugin) => (
              <div
                key={plugin.name}
                className="bg-white rounded-lg border border-gray-200 p-6 hover:border-blue-300 transition-colors"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-xl font-semibold text-gray-900">
                        {plugin.name}
                      </h3>
                      <span className="text-sm text-gray-500">v{plugin.version}</span>
                      {getStatusBadge(plugin)}
                    </div>
                    <p className="text-gray-600 mb-3">{plugin.description}</p>
                    
                    <div className="flex flex-wrap gap-4 text-sm text-gray-500">
                      <span>
                        <strong>Author:</strong> {plugin.author}
                      </span>
                      <span>
                        <strong>License:</strong> {plugin.license}
                      </span>
                      {plugin.homepage && (
                        <a
                          href={plugin.homepage}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-600 hover:text-blue-800"
                        >
                          Homepage →
                        </a>
                      )}
                    </div>

                    {plugin.dependencies && plugin.dependencies.length > 0 && (
                      <div className="mt-3">
                        <span className="text-sm text-gray-700">
                          <strong>Dependencies:</strong> {plugin.dependencies.join(', ')}
                        </span>
                      </div>
                    )}

                    {plugin.config && Object.keys(plugin.config).length > 0 && (
                      <details className="mt-3">
                        <summary className="text-sm text-gray-700 cursor-pointer hover:text-gray-900">
                          <Settings className="w-4 h-4 inline mr-1" />
                          Configuration
                        </summary>
                        <pre className="mt-2 bg-gray-50 border border-gray-200 rounded p-3 text-xs overflow-x-auto">
                          {JSON.stringify(plugin.config, null, 2)}
                        </pre>
                      </details>
                    )}
                  </div>

                  <div className="flex flex-col gap-2 ml-4">
                    {plugin.enabled ? (
                      <>
                        <Button
                          onClick={() => handleDisablePlugin(plugin.name)}
                          variant="secondary"
                          disabled={actionLoading === plugin.name}
                          className="whitespace-nowrap"
                        >
                          {actionLoading === plugin.name ? (
                            <RefreshCw className="w-4 h-4 animate-spin" />
                          ) : (
                            <>
                              <PowerOff className="w-4 h-4 mr-2" />
                              Disable
                            </>
                          )}
                        </Button>
                        <Button
                          onClick={() => handleReloadPlugin(plugin.name)}
                          variant="secondary"
                          disabled={actionLoading === plugin.name}
                          className="whitespace-nowrap"
                        >
                          {actionLoading === plugin.name ? (
                            <RefreshCw className="w-4 h-4 animate-spin" />
                          ) : (
                            <>
                              <RefreshCw className="w-4 h-4 mr-2" />
                              Reload
                            </>
                          )}
                        </Button>
                      </>
                    ) : (
                      <Button
                        onClick={() => handleEnablePlugin(plugin.name)}
                        variant="primary"
                        disabled={actionLoading === plugin.name}
                        className="whitespace-nowrap"
                      >
                        {actionLoading === plugin.name ? (
                          <RefreshCw className="w-4 h-4 animate-spin" />
                        ) : (
                          <>
                            <Power className="w-4 h-4 mr-2" />
                            Enable
                          </>
                        )}
                      </Button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6">
          <div className="flex items-start">
            <Info className="w-5 h-5 text-blue-600 mt-0.5 mr-3" />
            <div className="text-sm text-blue-800">
              <p className="font-semibold mb-2">About the Plugin System</p>
              <ul className="space-y-1 list-disc list-inside">
                <li>Plugins extend FastProxy without modifying core code</li>
                <li>Hot-reload capability allows updates without restart</li>
                <li>Each plugin can be enabled/disabled independently</li>
                <li>Configure plugins in config.yaml under the "plugins" section</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
