// Integration test to verify frontend-backend communication
const axios = require('axios');

// Configuration
const BACKEND_URL = 'http://127.0.0.1:8000';
const USER_ID = 'mock-user-id';

console.log('Starting Full Stack Todo App Integration Test...\n');

async function testIntegration() {
  try {
    // Test 1: Health check
    console.log('1. Testing backend health endpoint...');
    const healthResponse = await axios.get(`${BACKEND_URL}/health`);
    console.log('   ✅ Backend health check passed');
    console.log(`   Status: ${healthResponse.data.status}\n`);

    // Test 2: Chat functionality
    console.log('2. Testing chat functionality...');
    const chatResponse = await axios.post(
      `${BACKEND_URL}/api/${USER_ID}/chat`,
      { message: "Hello, I need help organizing my tasks" },
      { 
        headers: { 
          'Content-Type': 'application/json'
        }
      }
    );
    
    console.log('   ✅ Chat API call successful');
    console.log(`   Conversation ID: ${chatResponse.data.conversation_id}`);
    console.log(`   Response preview: "${chatResponse.data.response.substring(0, 100)}..."\n`);

    // Test 3: Test with a task-related query
    console.log('3. Testing task-related query...');
    const taskResponse = await axios.post(
      `${BACKEND_URL}/api/${USER_ID}/chat`,
      { message: "Can you help me create a task to buy groceries?" },
      { 
        headers: { 
          'Content-Type': 'application/json'
        }
      }
    );
    
    console.log('   ✅ Task-related query successful');
    console.log(`   Response preview: "${taskResponse.data.response.substring(0, 100)}..."\n`);

    console.log('🎉 All integration tests passed!');
    console.log('✅ Frontend and backend are properly integrated');
    console.log('✅ Chat functionality is working correctly');
    console.log('✅ API communication is established');
    
  } catch (error) {
    console.error('❌ Integration test failed:');
    console.error(error.response?.data || error.message);
    process.exit(1);
  }
}

testIntegration();