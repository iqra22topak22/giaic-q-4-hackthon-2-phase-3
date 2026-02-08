// frontend/lib/jwt-utils.ts
// Utility functions for handling JWT tokens with proper SSR support

// Function to decode JWT token
export const decodeJWT = (token: string): any => {
  if (typeof window === 'undefined') {
    // Server-side, we can't decode the token
    return null;
  }

  // Client-side, use jwt-decode
  const { jwtDecode } = require('jwt-decode');
  return jwtDecode(token);
};

// Function to check if token is expired
export const isTokenExpired = (token: string): boolean => {
  if (typeof window === 'undefined') {
    // Server-side, we can't determine if token is expired
    return true;
  }

  try {
    const decodedToken: any = decodeJWT(token);
    if (!decodedToken || !decodedToken.exp) {
      return true;
    }
    
    // Check if token has expired based on its payload
    return decodedToken.exp * 1000 < Date.now();
  } catch (error) {
    // If there's an error decoding the token, consider it expired
    console.error('Error decoding token:', error);
    return true;
  }
};