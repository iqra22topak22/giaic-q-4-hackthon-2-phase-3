import React, { useState, useEffect, useRef } from 'react';
import { ChatMessage } from './ChatMessage';
import { ChatInput } from './ChatInput';
import { chatService } from '../../services/chatService';
import { log, LogLevel } from '../../lib/logging';

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
}

interface ChatInterfaceProps {
  userId: string;
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({ userId }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Load conversation history when component mounts
  useEffect(() => {
    loadConversationHistory();
  }, []);

  // Save conversation to localStorage when messages change
  useEffect(() => {
    if (typeof window !== 'undefined') {
      try {
        const serializedMessages = JSON.stringify(
          messages.map(msg => ({
            ...msg,
            timestamp: msg.timestamp.toISOString()
          }))
        );
        localStorage.setItem(`chat_${userId}_messages`, serializedMessages);
      } catch (error) {
        log(LogLevel.ERROR, 'Error saving messages to localStorage', { userId, error });
      }
    }
  }, [messages, userId]);

  // Scroll to bottom when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadConversationHistory = async () => {
    try {
      setIsLoading(true);
      setError(null);

      // Try to load from localStorage first
      let loadedMessages: Message[] = [];
      if (typeof window !== 'undefined') {
        try {
          const serializedMessages = localStorage.getItem(`chat_${userId}_messages`);
          if (serializedMessages) {
            const parsedMessages = JSON.parse(serializedMessages);
            loadedMessages = parsedMessages.map((msg: any) => ({
              ...msg,
              timestamp: new Date(msg.timestamp)
            }));
          }
        } catch (error) {
          log(LogLevel.ERROR, 'Error loading messages from localStorage', { userId, error });
        }
      }

      // If no messages in localStorage, initialize with a welcome message
      if (loadedMessages.length === 0) {
        const welcomeMessage: Message = {
          id: 'welcome',
          role: 'assistant',
          content: 'Hello! I\'m your AI assistant for managing your todos. How can I help you today?',
          timestamp: new Date(),
        };

        loadedMessages = [welcomeMessage];
      }

      setMessages(loadedMessages);
    } catch (err: any) {
      setError('Failed to load conversation history');
      log(LogLevel.ERROR, 'Error loading conversation', { userId, error: err.message, errorStack: err.stack });

      // Initialize with welcome message if loading fails
      const welcomeMessage: Message = {
        id: 'welcome',
        role: 'assistant',
        content: 'Hello! I\'m your AI assistant for managing your todos. How can I help you today?',
        timestamp: new Date(),
      };

      setMessages([welcomeMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendMessage = async (content: string) => {
    if (!content.trim() || isLoading) return;

    try {
      setIsLoading(true);
      setError(null);

      // Add user message to the conversation
      const userMessage: Message = {
        id: Date.now().toString(),
        role: 'user',
        content,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, userMessage]);

      // Call the chat API
      const response = await chatService.sendMessage(userId, content);

      // Add assistant response to the conversation
      const assistantMessage: Message = {
        id: Date.now().toString(),
        role: 'assistant',
        content: response.content,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err: any) {
      setError('Failed to send message');
      log(LogLevel.ERROR, 'Error sending message', { userId, content, error: err.message, errorStack: err.stack });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-white rounded-lg shadow-md overflow-hidden">
      {/* Chat Header */}
      <div className="bg-blue-600 text-white p-4">
        <h2 className="text-xl font-semibold">Todo AI Assistant</h2>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 bg-gray-50">
        {messages.map((message) => (
          <ChatMessage
            key={message.id}
            message={message}
          />
        ))}
        {isLoading && (
          <div className="flex justify-start mb-4">
            <div className="bg-gray-200 rounded-lg p-3 max-w-xs">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Error Message */}
      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded m-4">
          {error}
        </div>
      )}

      {/* Input Area */}
      <div className="border-t border-gray-200 p-4 bg-white">
        <ChatInput
          onSendMessage={handleSendMessage}
          disabled={isLoading}
        />
      </div>
    </div>
  );
};