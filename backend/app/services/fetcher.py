import yt_dlp
import os
from typing import Dict, Any, Optional

class VideoFetcher:
    def __init__(self, download_path: str = "downloads"):
        self.download_path = download_path
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        
        # Proxy config
        self.proxy = os.getenv("HTTPS_PROXY") or os.getenv("HTTP_PROXY")

    def fetch_video_info(self, url: str) -> Dict[str, Any]:
        """
        Fetch video metadata without downloading.
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        if self.proxy:
            ydl_opts['proxy'] = self.proxy
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info

    def download_video(self, url: str, filename: Optional[str] = None) -> str:
        """
        Download video and return the file path.
        """
        ydl_opts = {
            'format': 'best',  # Avoid merging to remove ffmpeg dependency
            'outtmpl': f'{self.download_path}/%(title)s.%(ext)s',
            'quiet': True,
        }
        
        if self.proxy:
            ydl_opts['proxy'] = self.proxy
        
        if filename:
            ydl_opts['outtmpl'] = f'{self.download_path}/{filename}.%(ext)s'

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
            return file_path

if __name__ == "__main__":
    # Test
    fetcher = VideoFetcher()
    # print(fetcher.fetch_video_info("https://www.youtube.com/watch?v=BaW_jenozKc"))
