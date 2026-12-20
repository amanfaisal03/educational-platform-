from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from debug_toolbar.middleware import DebugToolbarMiddleware
from debug_toolbar.settings import DebugToolbarSettings

from apis.admin_search import search_router
from apis.student_search import search_router as student_search_router
from modules.search.client import create_search_client
from apis.materials import admin_router
from apis.auth import auth_router
from Config import settings

from fastapi import APIRouter

from apis.admin_courses import admin_courses_router
from apis.admin_materials import admin_materials_router
from apis.courses import materials_router
from apis.user_course import student_courses_router
from apis.grades import admin_courses_router as grades_router

courses_router = APIRouter()
courses_router.include_router(admin_courses_router)
courses_router.include_router(admin_materials_router)
courses_router.include_router(student_courses_router)
courses_router.include_router(materials_router)

@asynccontextmanager
async def lifespan(app: FastAPI):
    with create_search_client() as client:
        app.state.elasticsearch = client
        yield


app = FastAPI(
    lifespan=lifespan,
    title="Educational Platform API",
    description="API for managing courses, students, lessons, and authentication.",
    version="1.0.0",
    debug=settings.debug_toolbar_enabled,
)


def configure_debug_toolbar(app: FastAPI) -> None:
    if not settings.debug_toolbar_enabled:
        return

    app.add_middleware(
        DebugToolbarMiddleware,
        ALLOWED_HOSTS=settings.debug_toolbar_allowed_hosts,
        SHOW_TOOLBAR_CALLBACK="modules.debug_toolbar.show_toolbar",
        DEFAULT_PANELS=[
            panel for panel in DebugToolbarSettings().DEFAULT_PANELS
            if panel != "debug_toolbar.panels.redirects.RedirectsPanel"
        ],
        PANELS=[
            "modules.debug_toolbar.ApplicationSQLAlchemyPanel",
        ],
        DISABLE_PANELS=[
            "debug_toolbar.panels.profiling.ProfilingPanel",
        ],
    )

configure_debug_toolbar(app)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(auth_router)
app.include_router(courses_router)
app.include_router(admin_router)
app.include_router(grades_router)
app.include_router(search_router)
app.include_router(student_search_router)


@app.get("/api/v1/debug-toolbar/status", tags=["API v1 - Debug"])
def debug_toolbar_status() -> dict:
    return {
        "enabled": settings.debug_toolbar_enabled,
        "api_url": "/_debug_toolbar",
        "static_url": "/_debug_toolbar/static",
        "allowed_hosts": settings.debug_toolbar_allowed_hosts,
        "proxy_ready": True,
        "profiling_panel": "disabled",
    }
