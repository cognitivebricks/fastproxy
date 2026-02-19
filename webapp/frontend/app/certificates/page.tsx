'use client'

import { useState, useEffect } from 'react'
import { 
  Shield, Upload, RefreshCw, Download, Check, X, AlertTriangle,
  Calendar, Key, Globe, Lock, Clock, FileText, Plus, Settings
} from 'lucide-react'
import { apiClient } from '@/lib/api'
import Button from '@/components/Button'

export default function CertificatesPage() {
  const [activeTab, setActiveTab] = useState<'current' | 'self-signed' | 'letsencrypt' | 'upload'>('current')
  const [loading, setLoading] = useState(false)
  const [currentCert, setCurrentCert] = useState<any>(null)
  const [certbotStatus, setCertbotStatus] = useState<any>(null)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  // Self-signed form
  const [selfSignedForm, setSelfSignedForm] = useState({
    common_name: '',
    days_valid: 365,
    key_size: 4096,
    country: 'US',
    state: '',
    locality: '',
    organization: 'FastProxy'
  })

  // Let's Encrypt form
  const [letsEncryptForm, setLetsEncryptForm] = useState({
    domain: '',
    email: '',
    standalone: true,
    webroot_path: '',
    test_cert: false
  })

  // Upload form
  const [uploadForm, setUploadForm] = useState({
    cert_content: '',
    key_content: ''
  })

  useEffect(() => {
    loadCurrentCertificate()
    loadCertbotStatus()
  }, [])

  const loadCurrentCertificate = async () => {
    try {
      const data = await apiClient.getCurrentCertificate()
      setCurrentCert(data)
    } catch (err: any) {
      console.error('Failed to load certificate:', err)
    }
  }

  const loadCertbotStatus = async () => {
    try {
      const data = await apiClient.getCertbotStatus()
      setCertbotStatus(data)
    } catch (err: any) {
      console.error('Failed to load certbot status:', err)
    }
  }

  const handleGenerateSelfSigned = async () => {
    if (!selfSignedForm.common_name) {
      setError('Common name (domain) is required')
      return
    }

    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const response = await apiClient.generateSelfSignedCertificate(selfSignedForm)
      setSuccess(response.message)
      await loadCurrentCertificate()
      
      // Reset form
      setSelfSignedForm({
        ...selfSignedForm,
        common_name: '',
        state: '',
        locality: ''
      })
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate certificate')
    } finally {
      setLoading(false)
    }
  }

  const handleGenerateLetsEncrypt = async () => {
    if (!letsEncryptForm.domain || !letsEncryptForm.email) {
      setError('Domain and email are required')
      return
    }

    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const response = await apiClient.generateLetsEncryptCertificate(letsEncryptForm)
      setSuccess(response.message)
      await loadCurrentCertificate()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate Let\'s Encrypt certificate')
    } finally {
      setLoading(false)
    }
  }

  const handleUploadCertificate = async () => {
    if (!uploadForm.cert_content || !uploadForm.key_content) {
      setError('Both certificate and private key are required')
      return
    }

    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const response = await apiClient.uploadCertificate(uploadForm)
      setSuccess(response.message)
      await loadCurrentCertificate()
      
      // Reset form
      setUploadForm({ cert_content: '', key_content: '' })
    } catch (error: any) {
      setError(error.response?.data?.detail || 'Failed to upload certificate')
    } finally {
      setLoading(false)
    }
  }

  const handleRenewCertificate = async () => {
    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const response = await apiClient.renewCertificate(undefined)
      setSuccess('Certificate renewal initiated successfully')
      await loadCurrentCertificate()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to renew certificate')
    } finally {
      setLoading(false)
    }
  }

  const getDaysColor = (days: number) => {
    if (days < 7) return 'text-red-600'
    if (days < 30) return 'text-yellow-600'
    return 'text-green-600'
  }

  const getStatusBadge = (cert: any) => {
    if (!cert?.exists) {
      return <span className="px-3 py-1 text-sm bg-gray-100 text-gray-700 rounded-full">No Certificate</span>
    }
    if (cert.is_expired) {
      return <span className="px-3 py-1 text-sm bg-red-100 text-red-700 rounded-full flex items-center gap-1">
        <X className="h-4 w-4" /> Expired
      </span>
    }
    if (cert.days_until_expiry < 30) {
      return <span className="px-3 py-1 text-sm bg-yellow-100 text-yellow-700 rounded-full flex items-center gap-1">
        <AlertTriangle className="h-4 w-4" /> Expiring Soon
      </span>
    }
    return <span className="px-3 py-1 text-sm bg-green-100 text-green-700 rounded-full flex items-center gap-1">
      <Check className="h-4 w-4" /> Valid
    </span>
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
            <Shield className="h-8 w-8 text-primary-600" />
            SSL/TLS Certificate Management
          </h1>
          <p className="text-gray-600 mt-1">Manage SSL certificates for HTTPS connections</p>
        </div>
        <Button
          onClick={loadCurrentCertificate}
          variant="secondary"
          className="flex items-center gap-2"
        >
          <RefreshCw className="h-4 w-4" />
          Refresh
        </Button>
      </div>

      {/* Success/Error Messages */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <X className="h-5 w-5 text-red-600" />
            <p className="text-sm text-red-800">{error}</p>
          </div>
        </div>
      )}

      {success && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <Check className="h-5 w-5 text-green-600" />
            <p className="text-sm text-green-800 whitespace-pre-wrap">{success}</p>
          </div>
        </div>
      )}

      {/* Current Certificate Status */}
      {currentCert && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold text-gray-900 flex items-center gap-2">
              <FileText className="h-5 w-5" />
              Current Certificate Status
            </h2>
            {getStatusBadge(currentCert)}
          </div>

          {currentCert.exists ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Left Column */}
              <div className="space-y-4">
                <div>
                  <label className="text-sm font-medium text-gray-600">Common Name</label>
                  <p className="text-lg font-medium text-gray-900">{currentCert.common_name || 'N/A'}</p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-600">Issuer</label>
                  <p className="text-gray-900">{currentCert.issuer?.CN || currentCert.issuer?.O || 'N/A'}</p>
                  {currentCert.is_self_signed && (
                    <span className="text-xs text-gray-500">(Self-Signed)</span>
                  )}
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-600">Valid From</label>
                  <p className="text-gray-900">
                    {currentCert.not_before ? new Date(currentCert.not_before).toLocaleDateString() : 'N/A'}
                  </p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-600">Valid Until</label>
                  <p className="text-gray-900">
                    {currentCert.not_after ? new Date(currentCert.not_after).toLocaleDateString() : 'N/A'}
                  </p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-600">Days Until Expiry</label>
                  <p className={`text-lg font-semibold ${getDaysColor(currentCert.days_until_expiry)}`}>
                    {currentCert.days_until_expiry} days
                  </p>
                </div>
              </div>

              {/* Right Column */}
              <div className="space-y-4">
                <div>
                  <label className="text-sm font-medium text-gray-600">Serial Number</label>
                  <p className="text-sm text-gray-900 font-mono break-all">{currentCert.serial_number || 'N/A'}</p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-600">Key Algorithm</label>
                  <p className="text-gray-900">{currentCert.signature_algorithm || 'N/A'}</p>
                </div>

                {currentCert.key_size && (
                  <div>
                    <label className="text-sm font-medium text-gray-600">Key Size</label>
                    <p className="text-gray-900">{currentCert.key_size} bits</p>
                  </div>
                )}

                {currentCert.san_domains && currentCert.san_domains.length > 0 && (
                  <div>
                    <label className="text-sm font-medium text-gray-600">Subject Alternative Names</label>
                    <div className="flex flex-wrap gap-2 mt-1">
                      {currentCert.san_domains.map((domain: string, idx: number) => (
                        <span key={idx} className="px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded">
                          {domain}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                <div>
                  <label className="text-sm font-medium text-gray-600">Certificate Path</label>
                  <p className="text-sm text-gray-700 font-mono break-all">{currentCert.cert_path}</p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-600">Private Key Path</label>
                  <p className="text-sm text-gray-700 font-mono break-all">{currentCert.key_path}</p>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-8">
              <Shield className="h-16 w-16 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-600">No SSL certificate configured</p>
              <p className="text-sm text-gray-500 mt-2">Generate or upload a certificate to enable HTTPS</p>
            </div>
          )}

          {/* Renew Button for Let's Encrypt */}
          {currentCert.exists && !currentCert.is_self_signed && (
            <div className="mt-6 pt-6 border-t border-gray-200">
              <Button
                onClick={handleRenewCertificate}
                disabled={loading}
                className="flex items-center gap-2"
              >
                <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
                Renew Certificate
              </Button>
            </div>
          )}
        </div>
      )}

      {/* Tabs */}
      <div className="bg-white rounded-lg shadow">
        <div className="border-b border-gray-200">
          <nav className="flex -mb-px">
            <button
              onClick={() => setActiveTab('self-signed')}
              className={`px-6 py-4 text-sm font-medium border-b-2 transition-colors ${
                activeTab === 'self-signed'
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center gap-2">
                <Key className="h-4 w-4" />
                Self-Signed Certificate
              </div>
            </button>
            <button
              onClick={() => setActiveTab('letsencrypt')}
              className={`px-6 py-4 text-sm font-medium border-b-2 transition-colors ${
                activeTab === 'letsencrypt'
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center gap-2">
                <Globe className="h-4 w-4" />
                Let's Encrypt
              </div>
            </button>
            <button
              onClick={() => setActiveTab('upload')}
              className={`px-6 py-4 text-sm font-medium border-b-2 transition-colors ${
                activeTab === 'upload'
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center gap-2">
                <Upload className="h-4 w-4" />
                Upload Certificate
              </div>
            </button>
          </nav>
        </div>

        <div className="p-6">
          {/* Self-Signed Tab */}
          {activeTab === 'self-signed' && (
            <div className="space-y-6">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Generate Self-Signed Certificate</h3>
                <p className="text-sm text-gray-600 mb-6">
                  Create a self-signed certificate for testing or development. Not recommended for production.
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Common Name (Domain) *
                  </label>
                  <input
                    type="text"
                    value={selfSignedForm.common_name}
                    onChange={(e) => setSelfSignedForm({ ...selfSignedForm, common_name: e.target.value })}
                    placeholder="example.com or localhost"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Organization
                  </label>
                  <input
                    type="text"
                    value={selfSignedForm.organization}
                    onChange={(e) => setSelfSignedForm({ ...selfSignedForm, organization: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    State/Province
                  </label>
                  <input
                    type="text"
                    value={selfSignedForm.state}
                    onChange={(e) => setSelfSignedForm({ ...selfSignedForm, state: e.target.value })}
                    placeholder="California"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    City/Locality
                  </label>
                  <input
                    type="text"
                    value={selfSignedForm.locality}
                    onChange={(e) => setSelfSignedForm({ ...selfSignedForm, locality: e.target.value })}
                    placeholder="San Francisco"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Valid For (Days)
                  </label>
                  <input
                    type="number"
                    value={selfSignedForm.days_valid}
                    onChange={(e) => setSelfSignedForm({ ...selfSignedForm, days_valid: parseInt(e.target.value) })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Key Size (bits)
                  </label>
                  <select
                    value={selfSignedForm.key_size}
                    onChange={(e) => setSelfSignedForm({ ...selfSignedForm, key_size: parseInt(e.target.value) })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  >
                    <option value={2048}>2048</option>
                    <option value={4096}>4096</option>
                  </select>
                </div>
              </div>

              <div className="flex justify-end pt-4">
                <Button
                  onClick={handleGenerateSelfSigned}
                  disabled={loading || !selfSignedForm.common_name}
                  className="flex items-center gap-2"
                >
                  <Plus className="h-4 w-4" />
                  {loading ? 'Generating...' : 'Generate Certificate'}
                </Button>
              </div>
            </div>
          )}

          {/* Let's Encrypt Tab */}
          {activeTab === 'letsencrypt' && (
            <div className="space-y-6">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Generate Let's Encrypt Certificate</h3>
                <p className="text-sm text-gray-600 mb-4">
                  Automatically obtain a free SSL certificate from Let's Encrypt. Requires domain verification.
                </p>
                {certbotStatus && !certbotStatus.installed && (
                  <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
                    <div className="flex items-start gap-3">
                      <AlertTriangle className="h-5 w-5 text-yellow-600 mt-0.5" />
                      <div>
                        <p className="text-sm text-yellow-800 font-medium">Certbot Not Installed</p>
                        <p className="text-sm text-yellow-700 mt-1">
                          Install certbot to use Let's Encrypt: <code className="bg-yellow-100 px-2 py-0.5 rounded">sudo apt install certbot</code> (Ubuntu)
                          or <code className="bg-yellow-100 px-2 py-0.5 rounded">brew install certbot</code> (macOS)
                        </p>
                      </div>
                    </div>
                  </div>
                )}
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Domain *
                  </label>
                  <input
                    type="text"
                    value={letsEncryptForm.domain}
                    onChange={(e) => setLetsEncryptForm({ ...letsEncryptForm, domain: e.target.value })}
                    placeholder="example.com"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  />
                  <p className="text-xs text-gray-500 mt-1">Must be a publicly accessible domain</p>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Email *
                  </label>
                  <input
                    type="email"
                    value={letsEncryptForm.email}
                    onChange={(e) => setLetsEncryptForm({ ...letsEncryptForm, email: e.target.value })}
                    placeholder="admin@example.com"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                  />
                  <p className="text-xs text-gray-500 mt-1">For renewal notifications</p>
                </div>

                <div className="md:col-span-2">
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={letsEncryptForm.standalone}
                      onChange={(e) => setLetsEncryptForm({ ...letsEncryptForm, standalone: e.target.checked })}
                      className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                    />
                    <span className="text-sm text-gray-700">
                      Use standalone mode (requires port 80 to be available)
                    </span>
                  </label>
                </div>

                {!letsEncryptForm.standalone && (
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Webroot Path
                    </label>
                    <input
                      type="text"
                      value={letsEncryptForm.webroot_path}
                      onChange={(e) => setLetsEncryptForm({ ...letsEncryptForm, webroot_path: e.target.value })}
                      placeholder="/var/www/html"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                    />
                  </div>
                )}

                <div className="md:col-span-2">
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={letsEncryptForm.test_cert}
                      onChange={(e) => setLetsEncryptForm({ ...letsEncryptForm, test_cert: e.target.checked })}
                      className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                    />
                    <span className="text-sm text-gray-700">
                      Use staging/test certificate (for testing, not valid for browsers)
                    </span>
                  </label>
                </div>
              </div>

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="flex items-start gap-3">
                  <AlertTriangle className="h-5 w-5 text-blue-600 mt-0.5" />
                  <div className="text-sm text-blue-800">
                    <p className="font-medium mb-1">Requirements:</p>
                    <ul className="list-disc list-inside space-y-1">
                      <li>Domain must point to this server's IP address</li>
                      <li>Port 80 must be accessible from the internet (for standalone mode)</li>
                      <li>Certbot must be installed on the server</li>
                      <li>Root/sudo access may be required</li>
                    </ul>
                  </div>
                </div>
              </div>

              <div className="flex justify-end pt-4">
                <Button
                  onClick={handleGenerateLetsEncrypt}
                  disabled={loading || !letsEncryptForm.domain || !letsEncryptForm.email || (certbotStatus && !certbotStatus.installed)}
                  className="flex items-center gap-2"
                >
                  <Globe className="h-4 w-4" />
                  {loading ? 'Generating...' : 'Generate Let\'s Encrypt Certificate'}
                </Button>
              </div>
            </div>
          )}

          {/* Upload Tab */}
          {activeTab === 'upload' && (
            <div className="space-y-6">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Upload Existing Certificate</h3>
                <p className="text-sm text-gray-600 mb-6">
                  Upload a certificate and private key obtained from a Certificate Authority.
                </p>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Certificate (PEM Format) *
                </label>
                <textarea
                  value={uploadForm.cert_content}
                  onChange={(e) => setUploadForm({ ...uploadForm, cert_content: e.target.value })}
                  placeholder="-----BEGIN CERTIFICATE-----&#10;...&#10;-----END CERTIFICATE-----"
                  rows={10}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 font-mono text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Private Key (PEM Format) *
                </label>
                <textarea
                  value={uploadForm.key_content}
                  onChange={(e) => setUploadForm({ ...uploadForm, key_content: e.target.value })}
                  placeholder="-----BEGIN PRIVATE KEY-----&#10;...&#10;-----END PRIVATE KEY-----"
                  rows={10}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 font-mono text-sm"
                />
                <p className="text-xs text-gray-500 mt-1">⚠️ Keep your private key secure and never share it</p>
              </div>

              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <div className="flex items-start gap-3">
                  <Lock className="h-5 w-5 text-yellow-600 mt-0.5" />
                  <div className="text-sm text-yellow-800">
                    <p className="font-medium mb-1">Security Note:</p>
                    <p>The private key will be stored securely on the server with restricted permissions (0600). Never share your private key publicly.</p>
                  </div>
                </div>
              </div>

              <div className="flex justify-end pt-4">
                <Button
                  onClick={handleUploadCertificate}
                  disabled={loading || !uploadForm.cert_content || !uploadForm.key_content}
                  className="flex items-center gap-2"
                >
                  <Upload className="h-4 w-4" />
                  {loading ? 'Uploading...' : 'Upload Certificate'}
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Help Section */}
      <div className="bg-gray-50 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Settings className="h-5 w-5" />
          Configuration
        </h3>
        <div className="space-y-3 text-sm text-gray-700">
          <p>After generating or uploading a certificate, update your <code className="bg-gray-200 px-2 py-0.5 rounded">.env</code> file:</p>
          <pre className="bg-white border border-gray-200 rounded p-4 overflow-x-auto">
{`NODE_ENV=production
SSL_CERTFILE=/path/to/cert.pem
SSL_KEYFILE=/path/to/key.pem`}
          </pre>
          <p className="mt-3">Then restart the backend server to apply changes:</p>
          <pre className="bg-white border border-gray-200 rounded p-4">
{`cd webapp/backend
python main.py`}
          </pre>
        </div>
      </div>
    </div>
  )
}
