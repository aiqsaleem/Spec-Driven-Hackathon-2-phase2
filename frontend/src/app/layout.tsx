import type { Metadata } from 'next';
import { AuthProvider } from '@/lib/auth/AuthProvider';
import { ThemeProvider } from '@/contexts/ThemeContext';
import '@/styles/globals.css';

export const metadata: Metadata = {
  title: 'Todo App - Manage Your Tasks',
  description: 'A modern, responsive task management application built with Next.js. Manage your tasks efficiently with authentication, real-time updates, and an intuitive interface.',
  keywords: ['todo', 'task management', 'productivity', 'tasks', 'next.js'],
  authors: [{ name: 'Todo App Team' }],
  viewport: 'width=device-width, initial-scale=1',
  themeColor: '#3b82f6',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <ThemeProvider>
          <AuthProvider>
            {children}
          </AuthProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
