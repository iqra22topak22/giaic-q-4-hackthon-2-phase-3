# Testing Data Addition to Neon Database

Once you have properly configured your Neon database connection, you can test adding data with the following steps:

## Manual Testing Steps

1. Make sure your backend is running:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

2. Register a new user through the frontend (or use the API directly):
   - Navigate to the signup page on the frontend
   - Or make a POST request to register a user

3. Create a new task:
   - Log in to the application
   - Navigate to the dashboard
   - Add a new task using the form

4. Verify the data was stored:
   - Check that the task appears in the task list
   - You can also check directly in your Neon database dashboard

## API Testing (using curl)

You can also test the API endpoints directly:

1. Create a mock user (for development):
   ```bash
   # This assumes you're using the mock user functionality in development
   # The actual endpoint depends on your authentication implementation
   ```

2. Add a task for the user:
   ```bash
   curl -X POST http://127.0.0.1:8000/api/mock-user-id/tasks \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer your-jwt-token-if-required" \
     -d '{
       "title": "Test task from Neon integration",
       "description": "This task was added to verify Neon database connectivity",
       "completed": false
     }'
   ```

3. Retrieve the tasks:
   ```bash
   curl -X GET http://127.0.0.1:8000/api/mock-user-id/tasks \
     -H "Authorization: Bearer your-jwt-token-if-required"
   ```

## Expected Behavior

- When you add a task through the frontend, it should be stored in your Neon database
- When you refresh the page or access the task list from another device, the same data should appear
- The data should persist even after restarting the backend server (unlike with SQLite)

## Verification

To verify that data is being stored in Neon:
1. Log into your Neon dashboard
2. Navigate to your project
3. Go to the SQL Editor
4. Run a query like `SELECT * FROM task;` to see your stored tasks

## Common Issues

- If tasks aren't saving, check that your DATABASE_URL in the .env file is correct
- Make sure your Neon database is not paused (inactive projects may pause compute)
- Verify that your application has the necessary permissions to read/write to the database