from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="Video Automation API", version="0.1.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount downloads directory
os.makedirs("downloads", exist_ok=True)
app.mount("/downloads", StaticFiles(directory="downloads"), name="downloads")

# Mount processed_videos directory
os.makedirs("processed_videos", exist_ok=True)
app.mount("/processed_videos", StaticFiles(directory="processed_videos"), name="processed_videos")



from app.api import videos
from app.core.database import engine, Base
from app.models import sql_video

Base.metadata.create_all(bind=engine)

app.include_router(videos.router, prefix="/api/videos", tags=["videos"])

@app.get("/")
async def root():
    return {"message": "Video Automation API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
