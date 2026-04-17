import React from 'react';

interface ChatMessageProps {
  role: 'user' | 'assistant' | 'system';
  content: string;
  hasToolCalls?: boolean;
  createdAt: string;
}

export function ChatMessage({ role, content, hasToolCalls, createdAt }: ChatMessageProps) {
  const isUser = role === 'user';
  const isSystem = role === 'system';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div
        className={`max-w-[80%] rounded-lg px-4 py-3 ${
          isUser
            ? 'bg-blue-600 text-white'
            : isSystem
            ? 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 italic'
            : 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100'
        }`}
      >
        <div className="flex items-start gap-2">
          {!isUser && (
            <div className="flex-shrink-0 w-6 h-6 rounded-full bg-blue-500 flex items-center justify-center text-white text-xs font-bold">
              AI
            </div>
          )}
          <div className="flex-1">
            <p className="whitespace-pre-wrap break-words">{content}</p>
            {hasToolCalls && (
              <div className="mt-2 text-xs opacity-75">
                🔧 Used tools to complete this action
              </div>
            )}
            <div className={`text-xs mt-1 ${isUser ? 'text-blue-200' : 'text-gray-500 dark:text-gray-400'}`}>
              {new Date(createdAt).toLocaleTimeString()}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
