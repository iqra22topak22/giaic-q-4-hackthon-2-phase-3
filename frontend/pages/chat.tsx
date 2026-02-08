// pages/chat.tsx
import React, { useEffect, useState } from 'react';
import { ChatInterface } from '../components/Chat/ChatInterface';
import { useAuth } from '../contexts/AuthContext';

const ChatPage: React.FC = () => {
  const { userSession, isLoading: authLoading } = useAuth();
  const [userId, setUserId] = useState<string | null>(null);

  useEffect(() => {
    if (userSession) {
      setUserId(userSession.userId);
    }
  }, [userSession]);

  if (authLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500 mb-4"></div>
          <p className="text-lg text-gray-700">Loading chat...</p>
        </div>
      </div>
    );
  }

  if (!userSession?.isAuthenticated) {
    // In development, redirect to dev setup to initialize mock user
    if (process.env.NODE_ENV === 'development') {
      typeof window !== 'undefined' && (window.location.href = '/dev-setup');
      return (
        <div className="flex items-center justify-center min-h-screen bg-gray-50">
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500 mb-4"></div>
            <p className="text-lg text-gray-700">Setting up development environment...</p>
          </div>
        </div>
      );
    }

    // In production, show login requirement
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-red-600 mb-4">Authentication Required</h2>
          <p className="text-gray-700 mb-4">You must be logged in to access the chat.</p>
          <a href="/login" className="text-blue-600 hover:underline">Log in</a>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8 max-w-4xl">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800">Todo AI Assistant</h1>
        <p className="text-gray-600">Chat with your AI assistant to manage your tasks</p>
      </div>
      
      <div className="h-[600px] flex flex-col">
        <ChatInterface userId={userId} />
      </div>
    </div>
  );
};

export default ChatPage;