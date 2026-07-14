import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.config import settings
from app.database import engine
from app.routes import router as interaction_router

# ==============================================================================
# LOGGING & CORE LOGGER INITIALIZATION
# ==============================================================================
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("app_main")

# ==============================================================================
# APPLICATION LIFECYCLE MANAGEMENT (LIFESPAN)
# ==============================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages the startup and shutdown lifecycles of the application.
    Ensures asynchronous resources, connection pools, and client systems 
    are properly initialized and released without causing memory locks.
    """
    logger.info("Initializing system connectivity check sequences...")
    try:
        # Verify the database connection pool is reachable on application start
        async with engine.connect() as connection:
            logger.info("Database connection verification successful.")
    except Exception as e:
        logger.critical(f"Database infrastructure connectivity failure: {str(e)}")
        # We don't raise here to allow the process to boot, giving logs visibility,
        # but in strict CI architectures, raising an exception is preferred.

    yield  # Application runtime operations occur while suspended here

    logger.info("Executing system shutdown cleanup sequences...")
    # Cleanly close all background connection pools allocated by the engine
    await engine.dispose()
    logger.info("Asynchronous database engine pool completely disposed.")

# ==============================================================================
# INSTANTIATE FASTAPI CONTEXT
# ==============================================================================
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    debug=settings.DEBUG,
    lifespan=lifespan,
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

# ==============================================================================
# CROSS-ORIGIN RESOURCE SHARING (CORS) MIDDLEWARE CONFIGURATION
# ==============================================================================
# Dynamically loaded from ALLOWED_HOSTS within app/config.py to match your React frontend port
if settings.ALLOWED_HOSTS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.ALLOWED_HOSTS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    logger.info(f"CORS rules applied successfully for origins: {settings.ALLOWED_HOSTS}")

# ==============================================================================
# GLOBAL EXCEPTION HANDLING CORRIDORS
# ==============================================================================
@app.exception_handler(ValidationError)
async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
    """
    Intercepts unexpected internal Pydantic translation or validation faults.
    Returns a unified 422 error structure to simplify frontend Axios error handling.
    """
    logger.error(f"Global validation intercept triggered: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "message": "Schema validation constraint failure encountered."},
    )

@app.exception_handler(Exception)
async def universal_fallback_exception_handler(request: Request, exc: Exception):
    """
    Catches unhandled runtime server exceptions to prevent raw trace leaks.
    Protects sensitive backend data from being exposed to the client.
    """
    logger.error(f"Critical unhandled engine exception encountered: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unhandled execution anomaly occurred on the CRM server api layer."},
    )

# ==============================================================================
# ROUTE INJECTION ARCHITECTURE
# ==============================================================================
# Appends all interactions and AI endpoints under the versioned base prefix path (/api/v1)
app.include_router(interaction_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["System Diagnostics"])
async def system_health_check():
    """
    Basic endpoint used by cloud health checks or frontend connectivity verifiers.
    """
    return {
        "status": "healthy",
        "application": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
    }