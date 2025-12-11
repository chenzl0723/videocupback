from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class VideoInfo(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    uploader: Optional[str] = None
    duration: Optional[int] = None
    view_count: Optional[int] = None
    thumbnail: Optional[str] = None
    original_url: str
    tags: Optional[List[str]] = []
    analysis: Optional[Dict[str, Any]] = None
    is_downloaded: bool = False

class DownloadRequest(BaseModel):
    url: str
    filename: Optional[str] = None

class DownloadResponse(BaseModel):
    status: str
    file_path: str
    info: VideoInfo
