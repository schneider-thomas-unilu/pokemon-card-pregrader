"""Mount feature routers under the shared /api prefix.

Each feature router defines its own OpenAPI tags.
"""

from fastapi import APIRouter

from .analysis import router as analysis_router


router = APIRouter(prefix="/api")
router.include_router(analysis_router)
