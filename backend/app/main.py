from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import traceback
import sys

# Import routers
from app.controllers.auth_controller import router as auth_router
from app.controllers.shipment_controller import router as shipment_router
from app.controllers.payment_controller import router as payment_router
from app.controllers.dashboard_controller import router as dashboard_router
from app.controllers.admin_controller import router as admin_router

# Import models to ensure mapping (though schema is handled by postgres)
from app.models.base import Base
from app.config.database import engine

# Note: We rely on the `schema.sql` to construct the DB, but this validates the declarative base bindings.
# Base.metadata.create_all(bind=engine) 

app = FastAPI(
    title="Courier Management System API",
    description="Backend API for Courier Management System - ADBMS Project",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Update with frontend exact origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler for debugging
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    tb_str = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
    print(f"[GLOBAL EXCEPTION] {type(exc).__name__}: {str(exc)}", file=sys.stderr)
    print(f"[TRACEBACK]\n{tb_str}", file=sys.stderr)
    sys.stderr.flush()
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"{type(exc).__name__}: {str(exc)}",
            "traceback": tb_str.split("\n")[-5:]
        }
    )

# Include routers
app.include_router(auth_router)
app.include_router(shipment_router)
app.include_router(payment_router)
app.include_router(dashboard_router)
app.include_router(admin_router)

@app.get("/", tags=["Health"])
def health_check():
    """Root health check point"""
    return {"status": "ok", "message": "Courier Management System API is running."}
