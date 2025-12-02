"""API routers registration."""

from fastapi import APIRouter
from api.v1.agents import router as agents_router

# Create main API router
api_router = APIRouter()

# Include sub-routers
api_router.include_router(agents_router)
