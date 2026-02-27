'use client';

import React from 'react';
import { useRouter } from 'next/navigation';

interface NavigationProps {
  variant?: 'default' | 'signin' | 'signup';
}

export const Navigation: React.FC<NavigationProps> = ({ variant = 'default' }) => {
  const router = useRouter();

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => router.push('/')}>
            <div className="w-8 h-8 bg-gradient-to-br from-indigo-600 to-purple-600 rounded-lg flex items-center justify-center">
              <svg
                className="w-5 h-5 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
                />
              </svg>
            </div>
            <span className="text-xl font-bold text-gray-900">
              The Evolution of Todo
            </span>
          </div>

          {/* Center Navigation - Hidden on mobile */}
          <div className="hidden md:flex items-center gap-8">
            <a
              href="#features"
              className="text-gray-600 hover:text-gray-900 font-medium transition-colors"
            >
              Features
            </a>
            <a
              href="#how-it-works"
              className="text-gray-600 hover:text-gray-900 font-medium transition-colors"
            >
              How it Works
            </a>
            <a
              href="#pricing"
              className="text-gray-600 hover:text-gray-900 font-medium transition-colors"
            >
              Pricing
            </a>
            <a
              href="#resources"
              className="text-gray-600 hover:text-gray-900 font-medium transition-colors"
            >
              Resources
            </a>
          </div>

          {/* Right Actions */}
          <div className="flex items-center gap-4">
            {variant === 'default' && (
              <>
                <button
                  onClick={() => router.push('/sign-in')}
                  className="text-gray-600 hover:text-gray-900 font-medium transition-colors"
                >
                  Login
                </button>
                <button
                  onClick={() => router.push('/sign-up')}
                  className="px-6 py-2 bg-gradient-to-r from-indigo-600 to-indigo-700 text-white font-semibold rounded-lg hover:from-indigo-700 hover:to-indigo-800 transition-all duration-200 shadow-sm hover:shadow-md"
                >
                  Start Free
                </button>
              </>
            )}

            {variant === 'signin' && (
              <button
                onClick={() => router.push('/sign-up')}
                className="px-6 py-2 bg-gradient-to-r from-indigo-600 to-indigo-700 text-white font-semibold rounded-lg hover:from-indigo-700 hover:to-indigo-800 transition-all duration-200 shadow-sm hover:shadow-md"
              >
                Sign up
              </button>
            )}

            {variant === 'signup' && (
              <button
                onClick={() => router.push('/sign-in')}
                className="px-6 py-2 bg-gradient-to-r from-indigo-600 to-indigo-700 text-white font-semibold rounded-lg hover:from-indigo-700 hover:to-indigo-800 transition-all duration-200 shadow-sm hover:shadow-md"
              >
                Sign in
              </button>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};
