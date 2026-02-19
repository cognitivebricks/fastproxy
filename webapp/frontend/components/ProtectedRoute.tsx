'use client'

import { useEffect } from 'react'
import { useRouter, usePathname } from 'next/navigation'
import { apiClient } from '@/lib/api'

export default function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const router = useRouter()
  const pathname = usePathname()

  useEffect(() => {
    // Allow access to login page without auth
    if (pathname === '/login') {
      return
    }

    // Check if authenticated
    if (!apiClient.isAuthenticated()) {
      router.push('/login')
    }
  }, [pathname, router])

  // Show loading while checking auth
  if (pathname !== '/login' && !apiClient.isAuthenticated()) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="text-gray-600 mt-4">Checking authentication...</p>
        </div>
      </div>
    )
  }

  return <>{children}</>
}
