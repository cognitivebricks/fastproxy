'use client'

import { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import { useRouter, usePathname } from 'next/navigation'
import { apiClient } from '@/lib/api'

interface AuthContextType {
  isAuthenticated: boolean
  username: string | null
  login: (username: string, password: string) => Promise<void>
  logout: () => void
  loading: boolean
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [username, setUsername] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const router = useRouter()
  const pathname = usePathname()

  useEffect(() => {
    // Check if user is authenticated on mount
    const checkAuth = () => {
      const authenticated = apiClient.isAuthenticated()
      const user = apiClient.getUsername()
      
      setIsAuthenticated(authenticated)
      setUsername(user)
      setLoading(false)

      // Redirect to login if not authenticated and not already on login page
      if (!authenticated && pathname !== '/login') {
        router.push('/login')
      }
    }

    checkAuth()
  }, [pathname, router])

  const login = async (username: string, password: string) => {
    try {
      await apiClient.login(username, password)
      setIsAuthenticated(true)
      setUsername(username)
      router.push('/')
    } catch (error) {
      setIsAuthenticated(false)
      setUsername(null)
      throw error
    }
  }

  const logout = () => {
    apiClient.logout()
    setIsAuthenticated(false)
    setUsername(null)
    router.push('/login')
  }

  return (
    <AuthContext.Provider value={{ isAuthenticated, username, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
