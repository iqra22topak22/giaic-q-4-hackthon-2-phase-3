from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    # Skip database initialization for now
    print("Application startup")
    yield
    # Shutdown (if needed)
    print("Application shutdown")

app = FastAPI(
    title="Todo API",
    description="Backend API for the Todo Web Application",
    version="1.0.0",
    lifespan=lifespan
)

import os

# Configure CORS middleware
allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "https://full-stack-todo-iqra22topak22s-projects.vercel.app",  # Production Vercel URL
]

# Add any additional origins from environment variables
cors_env_var = os.getenv("CORS_ALLOWED_ORIGINS") or os.getenv("ALLOWED_ORIGINS")
if cors_env_var:
    origins_list = [origin.strip() for origin in cors_env_var.split(",") if origin.strip()]
    allowed_origins.extend(origins_list)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "Backend is running successfully"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "Backend is running successfully"}