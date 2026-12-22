from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import models
from database import engine, SessionLocal
from routers import auth_router, complaint_router, admin_router
from auth import hash_password

models.Base.metadata.create_all(bind=engine)
app=FastAPI(title="CityCare API",description="City Complaint & Service Request Platform",version="1.0.0")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

def create_default_admin():
    db = SessionLocal()
    try:
        admin = db.query(models.User).filter(
            models.User.email == "admin@citycare.com"
        ).first()

        if not admin:
            admin = models.User(
                name="CityCare Admin",
                email="admin@citycare.com",
                password=hash_password("Admin@123"),
                role="admin"
            )
            db.add(admin)
        else:
            admin.password = hash_password("Admin@123")
            admin.role = "admin"

        db.commit()
    finally:
        db.close()

create_default_admin()
app.include_router(auth_router.router);app.include_router(complaint_router.router);app.include_router(admin_router.router)
@app.get("/")
def home(): return {"message":"CityCare API is running","project":"City Complaint & Service Request Platform"}
