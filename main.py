# main.py
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database.db import Base, engine
from app.routes import auth_routes, task_routes, user_routes
from app.private_routes import admin
from app.database.seed_rbac import seed_rbac
import asyncio
#middleware
from app.middleware import RateLimitMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Correct way: Create ALL tables at once using SQLAlchemy metadata
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine, checkfirst=True)

    # Run the RBAC seeder in a thread (safe for sync DB operations)
    print("Seeding RBAC data (roles & permissions)")
    await asyncio.to_thread(seed_rbac)

    print("Application startup complete! Ready to accept requests.")
    yield

    # Optional cleanup on shutdown
    print("Shutting down")


# FastAPI app instance
app = FastAPI(
    title="Task Manager API",
    version="1.0.0",
    description="A secure task management system with RBAC",
    lifespan=lifespan
)

# Add middleware 
app.add_middleware(RateLimitMiddleware)

# Include routers
app.include_router(admin.router,prefix="/admin", tags=["Admin"])
app.include_router(auth_routes.router, prefix="/auth", tags=["Auth"])
app.include_router(user_routes.router)
app.include_router(task_routes.router, prefix="/tasks", tags=["Tasks"])


# Root endpoint
@app.get("/")
async def home():
    return {
        "message": "Welcome to the Task Manager API",
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc"
    }