from fastapi import FastAPI
from .database import engine, Base
from .routers import entities, similarity, config

app = FastAPI(
    title="Entity Similarity MVP",
    description="API for the entity similarity and matching system.",
    version="0.1.0",
)

# This line tells SQLAlchemy to create all the tables defined in database.py
# (if they don't exist already) when the application starts.
Base.metadata.create_all(bind=engine)

# Include the API routers
app.include_router(entities.router)
app.include_router(similarity.router)
app.include_router(config.router)

@app.get("/", tags=["Root"])
async def read_root():
    """A simple health check endpoint."""
    return {"status": "ok", "message": "Welcome to the Entity Similarity API!"}