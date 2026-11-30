from fastapi import APIRouter

from app.api.v1 import agents, episodes, internal, projects, tasks

router = APIRouter()
router.include_router(projects.router, prefix="/projects", tags=["projects"])
router.include_router(agents.router, prefix="/agents", tags=["agents"])
router.include_router(episodes.router, prefix="/episodes", tags=["episodes"])
router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
router.include_router(internal.router, prefix="/internal", tags=["internal"])
