from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import os

from app.database import SessionLocal, engine, Base
from app.models import User  # Добавьте этот импорт!
from app.routes import admin, files, users

Base.metadata.create_all(bind=engine)

app = FastAPI(title="File Upload Service")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Create templates
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(files.router, prefix="/api/files", tags=["files"])
app.include_router(users.router, prefix="/api/users", tags=["users"])

# Create upload directories
os.makedirs("uploads/pdf", exist_ok=True)
os.makedirs("uploads/images", exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/users", response_class=HTMLResponse)
async def users_page(request: Request):
    return templates.TemplateResponse("users.html", {"request": request})

# Простой тестовый эндпоинт
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "Service is running"}

