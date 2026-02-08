import React from 'react';
import { format } from 'date-fns';

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
}

interface ChatMessageProps {
  message: Message;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const isUser = message.role === 'user';
  const isAssistant = message.role === 'assistant';
  const isSystem = message.role === 'system';

  const getUserAvatar = () => (
    <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center text-white font-bold">
      U
    </div>
  );

  const getAssistantAvatar = () => (
    <div className="flex-shrink-0 w-8 h-8 rounded-full bg-green-500 flex items-center justify-center text-white font-bold">
      AI
    </div>
  );

  const getSystemAvatar = () => (
    <div className="flex-shrink-0 w-8 h-8 rounded-full bg-yellow-500 flex items-center justify-center text-white font-bold">
      S
    </div>
  );

  return (
    <div className={`flex mb-4 ${isUser ? 'justify-end' : 'justify-start'}`}>
      {!isUser && (isAssistant ? getAssistantAvatar() : getSystemAvatar())}
      
      <div 
        className={`mx-2 max-w-[80%] ${
          isUser 
            ? 'bg-blue-500 text-white rounded-br-none rounded-tr-lg rounded-bl-lg rounded-tl-lg' 
            : isAssistant
              ? 'bg-gray-200 text-gray-800 rounded-bl-none rounded-tl-lg rounded-br-lg rounded-tr-lg'
              : 'bg-yellow-100 text-yellow-800 rounded-lg'
        }`}
      >
        <div className="p-3">
          <div className="whitespace-pre-wrap">{message.content}</div>
          <div 
            className={`text-xs mt-1 ${
              isUser ? 'text-blue-200' : isAssistant ? 'text-gray-500' : 'text-yellow-600'
            }`}
          >
            {format(message.timestamp, 'HH:mm')}
          </div>
        </div>
      </div>
      
      {isUser && getUserAvatar()}
    </div>
  );
};