// frontend/src/services/chatService.ts
import { getCurrentToken } from '../lib/auth';
import { log, LogLevel } from '../lib/logging';

interface SendMessageRequest {
  message: string;
}

interface SendMessageResponse {
  content: string;
}

class ChatService {
  private baseUrl: string;

  constructor() {
    this.baseUrl = process.env.NEXT_PUBLIC_BACKEND_API_URL || process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
  }

  async sendMessage(userId: string, message: string): Promise<SendMessageResponse> {
    log(LogLevel.INFO, 'Sending message to chat API', { userId, messageLength: message.length });

    try {
      const startTime = Date.now();
      const token = getCurrentToken();

      // Prepare headers based on whether we have a token
      const headers: Record<string, string> = {
        'Content-Type': 'application/json',
      };

      // Only add Authorization header if we have a token
      // In development with mock users, we might not have a token
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      const response = await fetch(`${this.baseUrl}/api/${userId}/chat`, {
        method: 'POST',
        headers,
        body: JSON.stringify({ message }),
      });

      const duration = Date.now() - startTime;
      log(LogLevel.INFO, 'Chat API response received', { userId, status: response.status, duration });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        const errorMessage = errorData.detail || `HTTP error! status: ${response.status}`;
        log(LogLevel.ERROR, 'Chat API request failed', { userId, status: response.status, error: errorMessage });
        throw new Error(errorMessage);
      }

      const data = await response.json();
      log(LogLevel.INFO, 'Message sent successfully', { userId, responseLength: data.content.length });
      return data;
    } catch (error: any) {
      log(LogLevel.ERROR, 'Error sending message', { userId, errorMessage: error.message, errorStack: error.stack });
      throw error;
    }
  }
}

export const chatService = new ChatService();