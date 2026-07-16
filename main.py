from fastapi import FastAPI

from api.routes import router

from db.database import Base, engine

# Import models so SQLAlchemy knows about them
from db.models import Test, Question

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Hiring Test Generator")

app.include_router(router)