'use client';

import React from 'react';
import { useRouter } from 'next/navigation';

export const CTA: React.FC = () => {
  const router = useRouter();

  return (
    <div className="bg-gray-50 dark:bg-gray-900 py-20 sm:py-24">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        {/* Main Heading */}
        <h2 className="text-4xl sm:text-5xl font-bold text-gray-900 dark:text-gray-100 mb-6 animate-fade-in whitespace-nowrap">
          Ready to transform your productivity?
        </h2>

        {/* Subheading */}
        <p className="text-lg sm:text-xl text-gray-600 dark:text-gray-300 mb-10 max-w-2xl mx-auto leading-relaxed animate-fade-in whitespace-nowrap">
          Join thousands of users who have revolutionized how they manage their tasks.
        </p>

        {/* CTA Button */}
        <button
          onClick={() => router.push('/sign-up')}
          className="group inline-flex items-center gap-2 px-8 py-4 bg-gradient-to-r from-indigo-600 to-indigo-700 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl hover:from-indigo-700 hover:to-indigo-800 transition-all duration-200 transform hover:-translate-y-0.5 animate-fade-in"
        >
          Start Using Todo
          <svg
            className="w-5 h-5 group-hover:translate-x-1 transition-transform"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M13 7l5 5m0 0l-5 5m5-5H6"
            />
          </svg>
        </button>
      </div>
    </div>
  );
};
