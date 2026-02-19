import axios, { AxiosInstance } from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001'

class ApiClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Add token to requests if available
    this.client.interceptors.request.use((config) => {
      const token = this.getToken()
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })

    // Handle 401 responses (token expired or invalid)
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Clear invalid token
          this.clearToken()
          // Redirect to login (if not already there)
          if (typeof window !== 'undefined' && !window.location.pathname.includes('/login')) {
            window.location.href = '/login'
          }
        }
        return Promise.reject(error)
      }
    )
  }

  private getToken(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('fastproxy_access_token')
    }
    return null
  }

  setToken(accessToken: string, refreshToken: string) {
    if (typeof window !== 'undefined') {
      localStorage.setItem('fastproxy_access_token', accessToken)
      localStorage.setItem('fastproxy_refresh_token', refreshToken)
    }
  }

  clearToken() {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('fastproxy_access_token')
      localStorage.removeItem('fastproxy_refresh_token')
      localStorage.removeItem('fastproxy_username')
    }
  }

  isAuthenticated(): boolean {
    return !!this.getToken()
  }

  getUsername(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('fastproxy_username')
    }
    return null
  }

  setUsername(username: string) {
    if (typeof window !== 'undefined') {
      localStorage.setItem('fastproxy_username', username)
    }
  }

  // Authentication
  async login(username: string, password: string) {
    const { data } = await this.client.post('/auth/login', { username, password })
    this.setToken(data.access_token, data.refresh_token)
    this.setUsername(data.username)
    return data
  }

  async logout() {
    this.clearToken()
  }

  async refreshToken() {
    if (typeof window === 'undefined') return
    
    const refreshToken = localStorage.getItem('fastproxy_refresh_token')
    if (!refreshToken) throw new Error('No refresh token available')
    
    const { data } = await this.client.post('/auth/refresh', {}, {
      headers: { Authorization: `Bearer ${refreshToken}` }
    })
    this.setToken(data.access_token, data.refresh_token)
    return data
  }

  async getHealth() {
    const { data } = await this.client.get('/health')
    return data
  }

  async getConfig() {
    const { data } = await this.client.get('/config')
    return data
  }

  async updateConfig(config: any) {
    const { data } = await this.client.put('/config', { config })
    return data
  }

  async getRoutes() {
    const { data } = await this.client.get('/routes')
    return data
  }

  async addRoute(route: any) {
    const { data } = await this.client.post('/routes', route)
    return data
  }

  async deleteRoute(path: string) {
    const { data } = await this.client.delete(`/routes/${path}`)
    return data
  }

  async getStats() {
    const { data } = await this.client.get('/stats')
    return data
  }

  async getApiKeys() {
    const { data } = await this.client.get('/keys')
    return data
  }

  async createApiKey(keyData: any) {
    const { data } = await this.client.post('/keys', keyData)
    return data
  }

  async revokeApiKey(keyId: string) {
    const { data } = await this.client.delete(`/keys/${keyId}`)
    return data
  }

  async restartProxy() {
    const { data } = await this.client.post('/proxy/restart')
    return data
  }

  async getLogs(limit: number = 100, level?: string) {
    const { data } = await this.client.get('/logs', {
      params: { limit, level },
    })
    return data
  }

  // Audit API
  async getAuditLogs(limit: number = 100, eventType?: string, offset: number = 0) {
    const { data } = await this.client.get('/audit/logs', {
      params: { limit, event_type: eventType, offset },
    })
    return data
  }

  async getAuditStats() {
    const { data } = await this.client.get('/audit/stats')
    return data
  }

  // Cache API
  async getCacheStats() {
    const { data } = await this.client.get('/cache/stats')
    return data
  }

  async clearCache() {
    const { data } = await this.client.post('/cache/clear')
    return data
  }

  // WAF API
  async getWafStats() {
    const { data } = await this.client.get('/waf/stats')
    return data
  }

  async getWafRules() {
    const { data } = await this.client.get('/waf/rules')
    return data
  }

  // Plugin Management API
  async getPlugins() {
    const { data } = await this.client.get('/api/plugins')
    return data
  }

  async getPlugin(name: string) {
    const { data } = await this.client.get(`/api/plugins/${name}`)
    return data
  }

  async enablePlugin(name: string) {
    const { data } = await this.client.post(`/api/plugins/${name}/enable`, {})
    return data
  }

  async disablePlugin(name: string) {
    const { data } = await this.client.post(`/api/plugins/${name}/disable`, {})
    return data
  }

  async reloadPlugin(name: string) {
    const { data } = await this.client.post(`/api/plugins/${name}/reload`, {})
    return data
  }

  // Certificate Management API
  async getCurrentCertificate() {
    const { data } = await this.client.get('/certificates/current')
    return data
  }

  async generateSelfSignedCertificate(params: {
    common_name: string
    days_valid?: number
    key_size?: number
    country?: string
    state?: string
    locality?: string
    organization?: string
  }) {
    const { data } = await this.client.post('/certificates/generate-self-signed', params)
    return data
  }

  async getCertbotStatus() {
    const { data } = await this.client.get('/certificates/certbot-status')
    return data
  }

  async generateLetsEncryptCertificate(params: {
    domain: string
    email: string
    standalone?: boolean
    webroot_path?: string
    test_cert?: boolean
  }) {
    const { data } = await this.client.post('/certificates/generate-letsencrypt', params)
    return data
  }

  async renewCertificate(domain?: string) {
    const { data } = await this.client.post('/certificates/renew', { domain })
    return data
  }

  async uploadCertificate(params: {
    cert_content: string
    key_content: string
    cert_filename?: string
    key_filename?: string
  }) {
    const { data } = await this.client.post('/certificates/upload', params)
    return data
  }
}

export const apiClient = new ApiClient()
export const api = apiClient  // Export as 'api' for convenience

