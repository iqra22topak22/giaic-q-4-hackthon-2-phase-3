// pages/dev-setup.tsx
import { useEffect } from 'react';
import { useRouter } from 'next/router';
import { useAuth } from '../contexts/AuthContext';

export default function DevSetup() {
  const { setMockUser } = useAuth();
  const router = useRouter();

  useEffect(() => {
    // Set up mock user in development
    if (process.env.NODE_ENV === 'development') {
      setMockUser('mock-user-id');
      // Redirect to chat page after setting up mock user
      router.push('/chat');
    } else {
      // In production, redirect to login
      router.push('/login');
    }
  }, [setMockUser, router]);

  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="text-center">
        <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500 mb-4"></div>
        <p className="text-lg text-gray-700">Setting up development environment...</p>
      </div>
    </div>
  );
}