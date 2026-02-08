# Troubleshooting Guide for Todo AI Chatbot

## Common Issues and Solutions

### 1. OpenAI API Key Issues
**Problem**: Getting errors related to OpenAI API key
**Solution**:
- Ensure `OPENAI_API_KEY` is set in your `.env` file
- Verify the API key is valid and has sufficient credits
- Check that the environment variable is accessible when running the application

### 2. Authentication Problems
**Problem**: Receiving 401 or 403 errors when using the chat API
**Solution**:
- Verify that JWT tokens are properly formatted: `Authorization: Bearer <token>`
- Ensure the user_id in the URL path matches the user_id in the JWT token
- Confirm that the user account exists and is active

### 3. Database Connection Issues
**Problem**: Database errors when storing conversations or messages
**Solution**:
- Check that the database URL is properly configured in `DATABASE_URL`
- Verify that the database server is running and accessible
- Ensure the required tables (conversations, messages) exist

### 4. Tool Execution Failures
**Problem**: AI agent recognizes intent but tool execution fails
**Solution**:
- Verify that the required parameters are provided for each tool call
- Check that the user has permission to access the requested resources
- Review the database constraints and relationships

### 5. Rate Limiting Issues
**Problem**: Requests being rejected due to rate limiting
**Solution**:
- The default rate limit is 10 requests per minute per IP
- Check the `Retry-After` header in the response for when to retry
- Consider adjusting the rate limits in `main.py` if needed

### 6. Conversation Persistence Problems
**Problem**: Conversation history not being maintained
**Solution**:
- Ensure the `conversation_id` is passed correctly in subsequent requests
- Verify that conversation records exist in the database
- Check that the user has ownership of the conversation

## Debugging Steps

### Enable Detailed Logging
Set the environment variable to increase logging verbosity:
```bash
LOG_LEVEL=DEBUG
```

### Check Database Tables
Verify that the required tables exist:
- `conversation`
- `message`

### Test Individual Components
1. Test authentication independently
2. Test tool functions directly
3. Test the AI agent separately from the API endpoint

## Performance Considerations

### API Response Times
- Monitor response times for the chat endpoint
- Consider implementing caching for frequently accessed data
- Optimize database queries for conversation history retrieval

### Resource Usage
- Monitor memory usage during AI processing
- Consider connection pooling for database operations
- Implement proper cleanup for temporary resources

## Security Considerations

### Input Sanitization
- All user inputs are validated before processing
- SQL injection prevention through parameterized queries
- XSS prevention through proper output encoding

### Access Control
- User isolation enforced at the database level
- JWT token validation on every request
- Conversation ownership verification

### Rate Limiting
- Implemented to prevent abuse
- Configurable limits based on IP address
- Proper headers returned for client handling