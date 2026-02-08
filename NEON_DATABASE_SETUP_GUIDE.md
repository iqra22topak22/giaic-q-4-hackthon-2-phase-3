# Setting up Neon Database for Your Todo App

## Step 1: Create a Neon Account and Project

1. Go to [Neon.tech](https://neon.tech) and sign up for an account
2. Create a new project in the Neon dashboard
3. Once created, you'll see your project dashboard with connection details

## Step 2: Get Your Connection String

1. In your Neon project dashboard, navigate to the "Connection Details" section
2. Select your preferred region and connection type (usually "Command Line" or "Application")
3. Copy the connection string in the format:
   ```
   postgresql://username:password@ep-xxx-neon-project-name.region.provider.neon.tech/dbname
   ```

## Step 3: Update Your Backend Configuration

1. Open the `.env` file in the `backend` directory
2. Replace the placeholder connection string with your actual Neon connection string:
   ```
   DATABASE_URL=postgresql+asyncpg://username:password@ep-xxx-neon-project-name.region.provider.neon.tech/dbname
   ```
3. Make sure to keep `ENVIRONMENT=local_with_db` for local development with the database

## Step 4: Install Dependencies

Make sure you have the required dependencies installed:
```bash
cd backend
pip install -r requirements.txt
```

## Step 5: Test the Connection

1. Make sure your Neon database is active (Neon databases may pause after inactivity)
2. Run the test script:
   ```bash
   python test_neon_connection.py
   ```
3. If successful, you should see a confirmation that the connection worked

## Step 6: Run the Application

1. Start the backend server:
   ```bash
   uvicorn main:app --reload
   ```
2. In a new terminal, start the frontend:
   ```bash
   cd frontend
   npm run dev
   ```
3. Access the application at http://localhost:3000 (or the next available port)

## Troubleshooting

- If you get authentication errors, verify your username and password in the connection string
- If you get SSL errors, try adding `?sslmode=require` to the end of your connection string
- Neon databases may pause after inactivity, so make sure yours is active in the dashboard
- If you're getting timeout errors, check your internet connection and firewall settings

## Important Notes

- Neon free tier has limitations on connections and compute time
- Remember to secure your database credentials and don't commit the .env file to version control
- For production deployments, make sure to use strong passwords and follow security best practices