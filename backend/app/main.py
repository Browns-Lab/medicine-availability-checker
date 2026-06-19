from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for the Medicine Availability Checker application.",
    version="0.1.0"
)

# CORS middleware configuration
# Allows requests from Vite's local dev server (http://localhost:5173) and any other origin
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "*",  # Wildcard to support any other origin as requested
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "project": "Medicine Availability API"
    }

# Include API routers under /api prefix
from app.routers import api_router
app.include_router(api_router, prefix="/api")

