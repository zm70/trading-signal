"""
Main FastAPI application for the Crypto Prediction App.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import logging
import time

from app.core.config import settings
from app.api.endpoints import router
from app.core.exceptions import CryptoPredictionError
from app.services.websocket_service import websocket_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A cryptocurrency trading signal application based on RSI analysis",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # Configure appropriately for production
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time header to responses."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.exception_handler(CryptoPredictionError)
async def crypto_prediction_exception_handler(request: Request, exc: CryptoPredictionError):
    """Handle custom application exceptions."""
    logger.error(f"Application error: {str(exc)}")
    return HTMLResponse(
        content=f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>CoinPulse</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body class="bg-light">
            <div class="container mt-5">
                <div class="row justify-content-center">
                    <div class="col-md-6">
                        <div class="card border-danger">
                            <div class="card-header bg-danger text-white">
                                <h4><i class="fas fa-exclamation-triangle me-2"></i>Application Error</h4>
                            </div>
                            <div class="card-body">
                                <p class="card-text">{str(exc)}</p>
                                <a href="/" class="btn btn-primary">Go Home</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """,
        status_code=500
    )


@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Debug mode: {settings.debug}")
    
    # Start WebSocket service
    await websocket_service.start()


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info(f"Shutting down {settings.app_name}")
    
    # Stop WebSocket service
    await websocket_service.stop()


# Include API routes
app.include_router(router, prefix=settings.api_prefix)

# Root endpoint - redirects to default BTC analysis
@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint - redirects to default BTC analysis."""
    # Redirect to BTC analysis using the router
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/BTC")

# Direct cryptocurrency analysis endpoint
@app.get("/{symbol}", response_class=HTMLResponse)
async def crypto_analysis_direct(
    symbol: str,
    interval: str = "1h",
    limit: int = 100
):
    """Direct cryptocurrency analysis endpoint."""
    # Use the API router to handle the analysis
    from app.api.endpoints import crypto_analysis
    return await crypto_analysis(symbol, interval, limit)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "timestamp": time.time()
    }

@app.get("/test-websocket")
async def test_websocket():
    """Test WebSocket functionality."""
    with open("test_websocket.html", "r") as f:
        content = f.read()
    return HTMLResponse(content=content)


@app.get("/test-fundamental")
async def test_fundamental():
    """Test fundamental analysis functionality."""
    with open("test_fundamental.html", "r") as f:
        content = f.read()
    return HTMLResponse(content=content)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )
