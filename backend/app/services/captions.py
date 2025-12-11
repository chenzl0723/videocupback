import os
import subprocess
from typing import Optional
import openai
from moviepy import VideoFileClip
import imageio_ffmpeg

class CaptionService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if self.api_key:
            openai.api_key = self.api_key

    async def generate_captions(self, video_path: str, output_path: str) -> str:
        """
        Generates captions for the video and burns them in.
        Returns the path to the video with captions.
        """
        if not self.api_key:
            print("Warning: OPENAI_API_KEY not found. Skipping captions.")
            return video_path

        try:
            # 1. Extract Audio
            print(f"Extracting audio from {video_path}...")
            audio_path = video_path.replace(".mp4", ".mp3")
            clip = VideoFileClip(video_path)
            clip.audio.write_audiofile(audio_path)
            clip.close()

            # 2. Transcribe with Whisper
            print("Transcribing audio...")
            with open(audio_path, "rb") as audio_file:
                transcript = openai.audio.transcriptions.create(
                    model="whisper-1", 
                    file=audio_file,
                    response_format="srt"
                )
            
            # 3. Save SRT
            srt_path = video_path.replace(".mp4", ".srt")
            with open(srt_path, "w", encoding="utf-8") as f:
                f.write(transcript)
            
            print(f"SRT saved to {srt_path}")

            # 4. Burn Subtitles with FFmpeg
            print("Burning subtitles...")
            
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            
            cmd = [
                ffmpeg_exe, "-y",
                "-i", video_path,
                "-vf", f"subtitles={srt_path}:force_style='Fontsize=16,PrimaryColour=&H00FFFFFF,BackColour=&H80000000,BorderStyle=3,Outline=0,Shadow=0,MarginV=20'",
                "-c:a", "copy",
                output_path
            ]
            
            subprocess.run(cmd, check=True)
            
            # Cleanup
            if os.path.exists(audio_path):
                os.remove(audio_path)
            # Keep SRT for debugging? Or remove. Let's remove to keep clean.
            if os.path.exists(srt_path):
                os.remove(srt_path)
                
            return output_path

        except Exception as e:
            print(f"Error generating captions: {e}")
            return video_path
