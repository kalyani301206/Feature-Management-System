from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers.auth import router as auth_router
from app.routers.environments import router as environment_router
from app.routers.flags import router as flag_router

app = FastAPI(
    title="Feature Flag Management System",
    description="Backend API for managing feature flags, targeting rules, and rollouts.",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(environment_router)
app.include_router(flag_router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
def read_root():
    return {"message": "Feature Flag Management System API is running"}