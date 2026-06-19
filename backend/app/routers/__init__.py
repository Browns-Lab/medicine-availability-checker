# API Routers package
# pyrefly: ignore [missing-import]
from fastapi import APIRouter
from app.routers.medicines import router as medicines_router
from app.routers.inventory import router as inventory_router
from app.routers.pharmacies import router as pharmacies_router

api_router = APIRouter()
api_router.include_router(medicines_router)
api_router.include_router(inventory_router)
api_router.include_router(pharmacies_router)
