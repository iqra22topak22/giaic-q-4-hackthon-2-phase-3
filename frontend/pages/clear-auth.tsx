import Head from 'next/head';
import { useRouter } from 'next/router';
import { useEffect } from 'react';
import { clearAuthData } from '../lib/auth';

export default function ClearAuthPage() {
  const router = useRouter();

  useEffect(() => {
    // Clear any problematic authentication data
    clearAuthData();
    
    // Redirect to home page after clearing auth data
    setTimeout(() => {
      router.push('/');
    }, 1000);
  }, [router]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <Head>
        <title>Clearing Authentication Data</title>
        <meta name="description" content="Clearing authentication data" />
      </Head>

      <div className="w-full max-w-md text-center">
        <div className="mb-10">
          <div className="mx-auto bg-gradient-to-r from-blue-500 to-indigo-600 w-20 h-20 rounded-2xl flex items-center justify-center mb-6 shadow-lg">
            <h1 className="text-3xl font-bold text-white">Todo</h1>
          </div>
          <h1 className="text-4xl font-bold text-gray-800 mb-3">Clearing Auth Data</h1>
          <p className="text-gray-600 text-lg">Authentication data has been cleared. Redirecting to home...</p>
        </div>
      </div>
    </div>
  );
}