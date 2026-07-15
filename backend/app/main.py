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

    yield  # Application runtime operations occur while suspended here

    logger.info("Executing system shutdown cleanup sequences...")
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
allowed_origins = [str(origin) for origin in settings.ALLOWED_HOSTS] if settings.ALLOWED_HOSTS else []
if "http://localhost:5173" not in allowed_origins:
    allowed_origins.append("http://localhost:5173")
if "http://127.0.0.1:5173" not in allowed_origins:
    allowed_origins.append("http://127.0.0.1:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
logger.info(f"CORS rules applied successfully for origins: {allowed_origins}")

# ==============================================================================
# GLOBAL EXCEPTION HANDLING CORRIDORS
# ==============================================================================
@app.exception_handler(ValidationError)
async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
    logger.error(f"Global validation intercept triggered: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "message": "Schema validation constraint failure encountered."},
    )

@app.exception_handler(Exception)
async def universal_fallback_exception_handler(request: Request, exc: Exception):
    """
    MODIFIED: Exposes the exact internal exception error trace to the console
    and back to the UI so we can diagnose the underlying root cause instantly.
    """
    import traceback
    print("\n" + "="*60)
    print("🚨 CRITICAL BACKEND RUNTIME EXCEPTION:")
    print(f"Error Type: {type(exc).__name__}")
    print(f"Error Message: {str(exc)}")
    print("="*60)
    traceback.print_exc()
    print("="*60 + "\n")
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": f"Server Error [{type(exc).__name__}]: {str(exc)}"},
    )

# ==============================================================================
# ROUTE INJECTION ARCHITECTURE
# ==============================================================================
app.include_router(interaction_router, prefix=settings.API_V1_STR)
app.include_router(interaction_router, prefix="/api") 
app.include_router(interaction_router)

@app.get("/", tags=["System Diagnostics"])
async def system_health_check():
    return {
        "status": "healthy",
        "application": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
    }