from fastapi import APIRouter
from app.api.v1.endpoints import bloggers, briefs, recommendations, upload, auth

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(upload.router, prefix="/upload", tags=["file-upload"])
api_router.include_router(bloggers.router, prefix="/bloggers", tags=["bloggers"])
api_router.include_router(briefs.router, prefix="/briefs", tags=["briefs"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])