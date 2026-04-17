'use client';

import { Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { ChatInterface } from '@/components/chat/ChatInterface';

function ChatPageContent() {
  const searchParams = useSearchParams();
  const conversationId = searchParams.get('id') || undefined;

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 p-4">
      <div className="max-w-5xl mx-auto">
        <div className="mb-4">
          <a
            href="/dashboard"
            className="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 text-sm font-medium"
          >
            ← Back to Dashboard
          </a>
        </div>
        <div className="h-[calc(100vh-8rem)]">
          <ChatInterface conversationId={conversationId} />
        </div>
      </div>
    </div>
  );
}

export default function ChatPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="text-gray-600 dark:text-gray-400">Loading chat...</div>
      </div>
    }>
      <ChatPageContent />
    </Suspense>
  );
}
