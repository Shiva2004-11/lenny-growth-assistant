from fastapi import FastAPI
from sqlalchemy.exc import SQLAlchemyError

# ==========================================================
# Database
# ==========================================================

from app.database.database import engine, Base

# Import all models so SQLAlchemy creates every table
import app.database.models

# ==========================================================
# API Routers
# ==========================================================

from app.api.routes.user import router as user_router
from app.api.routes.session import router as session_router
from app.api.routes import message
from app.api.routes import chat
from app.api.routes import document
from app.api.routes import auth
from app.api.routes import admin

# ==========================================================
# Create Database Tables
# ==========================================================

try:
    Base.metadata.create_all(bind=engine)
except SQLAlchemyError as exc:
    print("\nWARNING: Could not create database tables:")
    print(exc)
    print("Continuing startup without database migration.\n")

# ==========================================================
# FastAPI App
# ==========================================================

app = FastAPI(
    title="Lenny Growth Assistant",
    version="1.0.0",
    description="AI-powered conversational assistant built with FastAPI."
)

from fastapi.middleware.cors import CORSMiddleware

# ==========================================================
# Register Routers and Middleware
# ==========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:5176"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(user_router)
app.include_router(session_router)
app.include_router(message.router)
app.include_router(chat.router)
app.include_router(document.router)
app.include_router(auth.router)
app.include_router(admin.router)

# ==========================================================
# Root Endpoint
# ==========================================================

@app.get("/")
async def root():
    return {
        "message": "🚀 Lenny Growth Assistant API is running!"
    }