from fastapi import FastAPI

from app.api.process import router as process_router
from app.database.database import engine, Base
from app.models.task import Task


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Enterprise AI Collaboration Hub",
    version="1.0.0",
    description="Backend API for AI Agent Collaboration"
)


app.include_router(process_router)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Enterprise AI Collaboration Hub Backend is running!"
    }