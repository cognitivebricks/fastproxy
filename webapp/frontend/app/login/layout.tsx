import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Login - FastProxy Management',
  description: 'Sign in to FastProxy Management Console',
}

export default function LoginLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return <>{children}</>
}
