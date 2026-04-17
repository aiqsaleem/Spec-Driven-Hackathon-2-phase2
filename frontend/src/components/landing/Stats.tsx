'use client';

import React from 'react';

export const Stats: React.FC = () => {
  const stats = [
    {
      value: '50K+',
      label: 'Tasks Completed Daily',
      color: 'text-indigo-600 dark:text-indigo-400',
    },
    {
      value: '99.9%',
      label: 'Uptime Guaranteed',
      color: 'text-indigo-600 dark:text-indigo-400',
    },
    {
      value: '4.9★',
      label: 'User Rating',
      color: 'text-green-600 dark:text-green-400',
    },
    {
      value: '10M+',
      label: 'Tasks Tracked',
      color: 'text-indigo-600 dark:text-indigo-400',
    },
  ];

  return (
    <div className="bg-white dark:bg-gray-800 py-16 sm:py-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-2 gap-8 md:grid-cols-4">
          {stats.map((stat, index) => (
            <div
              key={index}
              className="text-center animate-fade-in"
              style={{ animationDelay: `${index * 100}ms` }}
            >
              <div className={`text-4xl sm:text-5xl font-bold ${stat.color} mb-2`}>
                {stat.value}
              </div>
              <div className="text-sm sm:text-base text-gray-600 dark:text-gray-300 font-medium">
                {stat.label}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
