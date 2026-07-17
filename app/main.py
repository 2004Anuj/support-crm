"""
App entrypoint.
1. Creates DB tables on startup (if they don't exist).
2. Registers the API routes.
3. Serves the static/ frontend folder at "/".
"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .database import Base, engine
from .routers import tickets

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Datastraw Support CRM", version="1.0.0")

# CORS open for simplicity/demo purposes since frontend + backend are same-origin anyway
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tickets.router)

# Serve the frontend. html=True makes "/" return index.html automatically.
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
