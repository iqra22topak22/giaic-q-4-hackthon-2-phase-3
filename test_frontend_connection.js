/**
 * Test script to verify frontend can connect to backend
 */

const { exec } = require('child_process');

console.log('Testing connection between frontend and backend...');

// Test the backend health endpoint
const testBackend = () => {
  console.log('\n1. Testing backend health endpoint...');
  
  const curlCmd = 'curl -X GET http://127.0.0.1:8000/health';
  
  exec(curlCmd, (error, stdout, stderr) => {
    if (error) {
      console.error('❌ Backend test failed:', error.message);
      return;
    }
    
    if (stderr) {
      console.error('❌ Backend test error:', stderr);
      return;
    }
    
    try {
      const response = JSON.parse(stdout);
      if (response.status === 'healthy') {
        console.log('✅ Backend is healthy and responding correctly');
        
        // Now test the chat endpoint with a mock request
        testChatEndpoint();
      } else {
        console.error('❌ Backend responded but with unhealthy status:', response);
      }
    } catch (parseError) {
      console.error('❌ Could not parse backend response:', parseError.message);
      console.log('Raw response:', stdout);
    }
  });
};

// Test the chat endpoint
const testChatEndpoint = () => {
  console.log('\n2. Testing chat endpoint...');
  
  // Using a mock user ID for testing
  const userId = 'test-user-id';
  const message = 'Hello, can you help me create a test task?';
  
  const curlCmd = `curl -X POST http://127.0.0.1:8000/api/${userId}/chat \\
    -H "Content-Type: application/json" \\
    -d '{"message":"${message}"}'`;

  exec(curlCmd, (error, stdout, stderr) => {
    if (error) {
      console.error('❌ Chat endpoint test failed:', error.message);
      return;
    }
    
    if (stderr) {
      console.error('❌ Chat endpoint test error:', stderr);
      return;
    }
    
    try {
      const response = JSON.parse(stdout);
      console.log('✅ Chat endpoint responded successfully');
      console.log('Response content preview:', response.content.substring(0, 100) + '...');
      
      console.log('\n🎉 Connection test completed successfully!');
      console.log('The frontend should be able to connect to the backend.');
    } catch (parseError) {
      console.error('❌ Could not parse chat response:', parseError.message);
      console.log('Raw response:', stdout);
    }
  });
};

// Run the tests
testBackend();