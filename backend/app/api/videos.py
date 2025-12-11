from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends, UploadFile, File
from typing import Optional
import shutil
import uuid
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.services.fetcher import VideoFetcher
from app.models.video import VideoInfo, DownloadRequest, DownloadResponse
from app.models.sql_video import Video
from app.core.database import get_db
import os

router = APIRouter()
fetcher = VideoFetcher()

@router.post("/fetch-info", response_model=VideoInfo)
async def fetch_video_info(request: DownloadRequest, db: Session = Depends(get_db)):
    try:
        # Check if exists in DB
        existing_video = db.query(Video).filter(Video.original_url == request.url).first()
        if existing_video:
            return VideoInfo(
                id=existing_video.id,
                title=existing_video.title,
                description=existing_video.description,
                uploader=existing_video.uploader,
                duration=existing_video.duration,
                view_count=existing_video.view_count,
                thumbnail=existing_video.thumbnail,
                original_url=existing_video.original_url,
                tags=existing_video.tags or [],
                analysis=existing_video.analysis_result,
                is_downloaded=bool(existing_video.file_path and os.path.exists(existing_video.file_path))
            )

        info = fetcher.fetch_video_info(request.url)
        
        # Save to DB
        video_db = Video(
            id=info.get('id'),
            title=info.get('title'),
            description=info.get('description'),
            uploader=info.get('uploader'),
            duration=info.get('duration'),
            view_count=info.get('view_count'),
            thumbnail=info.get('thumbnail'),
            original_url=request.url,
            tags=info.get('tags', [])
        )
        db.add(video_db)
        db.commit()
        db.refresh(video_db)

        return VideoInfo(
            id=video_db.id,
            title=video_db.title,
            description=video_db.description,
            uploader=video_db.uploader,
            duration=video_db.duration,
            view_count=video_db.view_count,
            thumbnail=video_db.thumbnail,
            original_url=video_db.original_url,
            tags=video_db.tags or [],
            is_downloaded=False
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/download", response_model=DownloadResponse)
async def download_video(request: DownloadRequest, db: Session = Depends(get_db)):
    try:
        # Fetch info first (or get from DB)
        existing_video = db.query(Video).filter(Video.original_url == request.url).first()
        
        if existing_video and existing_video.file_path and os.path.exists(existing_video.file_path):
             return DownloadResponse(
                status="already_downloaded",
                file_path=existing_video.file_path,
                info=VideoInfo(
                    id=existing_video.id,
                    title=existing_video.title,
                    description=existing_video.description,
                    uploader=existing_video.uploader,
                    duration=existing_video.duration,
                    view_count=existing_video.view_count,
                    thumbnail=existing_video.thumbnail,
                    original_url=existing_video.original_url,
                    tags=existing_video.tags or [],
                    is_downloaded=True
                )
            )

        # Download
        file_path = fetcher.download_video(request.url, request.filename)
        
        # Update or Create DB record
        if existing_video:
            existing_video.file_path = file_path
            db.commit()
            video_db = existing_video
        else:
            # Should fetch info again if not in DB (edge case)
            info_dict = fetcher.fetch_video_info(request.url)
            video_db = Video(
                id=info_dict.get('id'),
                title=info_dict.get('title'),
                description=info_dict.get('description'),
                uploader=info_dict.get('uploader'),
                duration=info_dict.get('duration'),
                view_count=info_dict.get('view_count'),
                thumbnail=info_dict.get('thumbnail'),
                original_url=request.url,
                file_path=file_path,
                tags=info_dict.get('tags', [])
            )
            db.add(video_db)
            db.commit()
            db.refresh(video_db)
        
        video_info = VideoInfo(
            id=video_db.id,
            title=video_db.title,
            description=video_db.description,
            uploader=video_db.uploader,
            duration=video_db.duration,
            view_count=video_db.view_count,
            thumbnail=video_db.thumbnail,
            original_url=video_db.original_url,
            tags=video_db.tags or [],
            is_downloaded=True
        )
        
        return DownloadResponse(
            status="success",
            file_path=file_path,
            info=video_info
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/analyze", response_model=VideoInfo)
async def analyze_video(request: DownloadRequest, db: Session = Depends(get_db)):
    try:
        # Check DB
        video = db.query(Video).filter(Video.original_url == request.url).first()
        if not video:
            raise HTTPException(status_code=404, detail="Video not found. Please fetch/download first.")
        
        if not video.file_path or not os.path.exists(video.file_path):
             raise HTTPException(status_code=400, detail="Video file not found locally. Please download first.")

        if video.analysis_result:
             return VideoInfo(
                id=video.id,
                title=video.title,
                description=video.description,
                uploader=video.uploader,
                duration=video.duration,
                view_count=video.view_count,
                thumbnail=video.thumbnail,
                original_url=video.original_url,
                tags=video.tags or [],
                analysis=video.analysis_result,
                is_downloaded=True
            )

        # Analyze
        if os.getenv("GEMINI_API_KEY"):
            from app.services.analyzer import VideoAnalyzer
            analyzer = VideoAnalyzer()
        else:
            from app.services.mock_analyzer import MockVideoAnalyzer
            analyzer = MockVideoAnalyzer()
            
        analysis = await analyzer.analyze_video_content(video.file_path, video.title)
        
        if "error" in analysis:
             raise HTTPException(status_code=500, detail=analysis["error"])

        # Save result
        video.analysis_result = analysis
        db.commit()
        db.refresh(video)

        return VideoInfo(
            id=video.id,
            title=video.title,
            description=video.description,
            uploader=video.uploader,
            duration=video.duration,
            view_count=video.view_count,
            thumbnail=video.thumbnail,
            original_url=video.original_url,
            tags=video.tags or [],
            analysis=video.analysis_result,
            is_downloaded=True
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class EditRequest(BaseModel):
    url: str
    strategy: str = "simple_cut"
    tts_text: Optional[str] = None
    auto_caption: bool = False

@router.post("/edit", response_model=DownloadResponse)
async def edit_video(request: EditRequest, db: Session = Depends(get_db)):
    try:
        # Check DB
        video = db.query(Video).filter(Video.original_url == request.url).first()
        if not video:
            raise HTTPException(status_code=404, detail="Video not found.")
        
        if not video.file_path or not os.path.exists(video.file_path):
             raise HTTPException(status_code=400, detail="Video file not found locally.")

        # Edit
        from app.services.editor import VideoEditor
        editor = VideoEditor()
        output_path = await editor.process_video(
            video.file_path, 
            request.strategy, 
            request.tts_text,
            request.auto_caption
        )
        
        # We could save the edited version as a new record or update the existing one.
        # For now, let's just return the path.
        
        return DownloadResponse(
            status="success",
            file_path=f"/processed_videos/{os.path.basename(output_path)}", # Return relative URL for frontend
            info=VideoInfo(
                id=video.id,
                title=f"Edited: {video.title}",
                original_url=video.original_url,
                thumbnail=video.thumbnail
            )
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class PublishRequest(BaseModel):
    url: str
    platform: str = "tiktok" # tiktok, youtube, instagram

@router.post("/publish")
async def publish_video(request: PublishRequest, db: Session = Depends(get_db)):
    try:
        # Check DB
        video = db.query(Video).filter(Video.original_url == request.url).first()
        if not video:
            raise HTTPException(status_code=404, detail="Video not found.")
        
        # Use edited file if available, otherwise original
        target_path = video.file_path
        if target_path:
            name, ext = os.path.splitext(target_path)
            edited_path = f"{name}_edited{ext}"
            if os.path.exists(edited_path):
                target_path = edited_path

        if not target_path or not os.path.exists(target_path):
             raise HTTPException(status_code=400, detail="Video file not found locally.")

        # Publish
        from app.services.publisher import PublisherService
        publisher = PublisherService()
        result = await publisher.publish_video(
            video_path=target_path,
            platform=request.platform,
            title=video.title,
            description=video.description or ""
        )
        
        return result

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/upload", response_model=VideoInfo)
async def upload_video(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        # Generate unique filename
        file_ext = os.path.splitext(file.filename)[1] or ".mp4"
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join("downloads", unique_filename)
        
        # Ensure downloads dir exists
        os.makedirs("downloads", exist_ok=True)
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Create DB record
        video_id = str(uuid.uuid4())
        video_db = Video(
            id=video_id,
            title=file.filename,
            description="Uploaded locally",
            uploader="Local User",
            duration=0, # Unknown without analysis
            view_count=0,
            thumbnail=None, # Could generate one later
            original_url=f"local://{unique_filename}",
            file_path=file_path,
            tags=["uploaded"]
        )
        db.add(video_db)
        db.commit()
        db.refresh(video_db)
        
        return VideoInfo(
            id=video_db.id,
            title=video_db.title,
            description=video_db.description,
            uploader=video_db.uploader,
            duration=video_db.duration,
            view_count=video_db.view_count,
            thumbnail=video_db.thumbnail,
            original_url=video_db.original_url,
            tags=video_db.tags or [],
            is_downloaded=True
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
