# app/api/v1/router.py - Main API Router (combines all module routes)
from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, inventory, hr, finance, orders, dashboard

# Create the main v1 router that combines all sub-routers
api_router = APIRouter()

# Register each module's routes
# Each router has its own prefix defined internally
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(inventory.router)
api_router.include_router(hr.router)
api_router.include_router(finance.router)
api_router.include_router(orders.router)
api_router.include_router(dashboard.router)
