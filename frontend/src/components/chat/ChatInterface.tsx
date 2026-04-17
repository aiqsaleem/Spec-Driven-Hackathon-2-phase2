'use client';

import React, { useState, useEffect } from 'react';
import { MessageList } from './MessageList';
import { VoiceInput } from './VoiceInput';
import { DocumentUpload } from './DocumentUpload';
import { chatApi, type ChatMessage } from '@/lib/api/chat';
import { useRouter } from 'next/navigation';

interface ChatInterfaceProps {
  conversationId?: string;
}

export function ChatInterface({ conversationId }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentConversationId, setCurrentConversationId] = useState<string | undefined>(conversationId);
  const router = useRouter();

  // Load conversation history if conversationId is provided
  useEffect(() => {
    if (conversationId) {
      loadConversationHistory(conversationId);
    }
  }, [conversationId]);

  const loadConversationHistory = async (convId: string) => {
    try {
      setIsLoading(true);
      const history = await chatApi.getConversationMessages(convId);
      setMessages(history);
      setError(null);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to load conversation';
      setError(errorMessage);
      if (errorMessage.includes('Session expired')) {
        router.push('/signin');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!inputValue.trim() || isLoading) {
      return;
    }

    const userMessage = inputValue.trim();
    setInputValue('');
    setError(null);

    // Optimistically add user message to UI
    const tempUserMessage: ChatMessage = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content: userMessage,
      has_tool_calls: false,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMessage]);
    setIsLoading(true);

    try {
      const response = await chatApi.sendMessage(userMessage, currentConversationId);

      // Update conversation ID if this was the first message
      if (!currentConversationId) {
        setCurrentConversationId(response.conversation_id);
        // Update URL to include conversation ID
        router.push(`/chat?id=${response.conversation_id}`);
      }

      // Replace temp message with actual user message and add assistant response
      const assistantMessage: ChatMessage = {
        id: response.message_id,
        role: 'assistant',
        content: response.message,
        has_tool_calls: response.tool_calls.length > 0,
        created_at: new Date().toISOString(),
      };

      setMessages((prev) => {
        // Remove temp message and add both user and assistant messages
        const withoutTemp = prev.filter((msg) => msg.id !== tempUserMessage.id);
        return [...withoutTemp, tempUserMessage, assistantMessage];
      });
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to send message';
      setError(errorMessage);

      // Remove optimistic user message on error
      setMessages((prev) => prev.filter((msg) => msg.id !== tempUserMessage.id));

      if (errorMessage.includes('Session expired')) {
        router.push('/signin');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(e as any);
    }
  };

  const handleVoiceTranscript = (transcript: string) => {
    // Append voice transcript to input
    setInputValue((prev) => {
      const separator = prev ? ' ' : '';
      return prev + separator + transcript;
    });
  };

  const handleDocumentText = (text: string, filename: string) => {
    // Set document text in input with filename prefix
    setInputValue(`[From ${filename}]\n\n${text}`);
  };

  return (
    <div className="flex flex-col h-full bg-white dark:bg-gray-800 rounded-lg shadow-lg">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200 dark:border-gray-700">
        <div>
          <h2 className="text-xl font-semibold text-gray-900 dark:text-gray-100">AI Task Assistant</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Ask me to create, list, update, or manage your tasks
          </p>
        </div>
      </div>

      {/* Error banner */}
      {error && (
        <div className="mx-6 mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p className="text-sm text-red-800 dark:text-red-200">{error}</p>
        </div>
      )}

      {/* Messages */}
      <MessageList messages={messages} isLoading={isLoading} />

      {/* Input */}
      <div className="border-t border-gray-200 dark:border-gray-700 p-4">
        <form onSubmit={handleSendMessage} className="flex gap-2">
          <div className="flex gap-2">
            <VoiceInput
              onTranscript={handleVoiceTranscript}
              disabled={isLoading}
            />
            <DocumentUpload
              onTextExtracted={handleDocumentText}
              disabled={isLoading}
            />
          </div>
          <textarea
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type, speak, or upload a document..."
            className="flex-1 px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none text-gray-900 dark:text-gray-100 dark:bg-gray-700 placeholder-gray-400 dark:placeholder-gray-500"
            rows={2}
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!inputValue.trim() || isLoading}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 dark:disabled:bg-gray-600 disabled:cursor-not-allowed transition-colors font-medium"
          >
            {isLoading ? 'Sending...' : 'Send'}
          </button>
        </form>
        <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
          Press Enter to send, Shift+Enter for new line • Click 🎤 for voice • Click 📎 for documents
        </p>
      </div>
    </div>
  );
}
