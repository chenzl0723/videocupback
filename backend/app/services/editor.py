from moviepy import VideoFileClip, TextClip, CompositeVideoClip, concatenate_videoclips, vfx
import os
from typing import Optional, List

class VideoEditor:
    def __init__(self, output_path: str = "processed_videos"):
        self.output_path = output_path
        if not os.path.exists(output_path):
            os.makedirs(output_path)

    async def process_video(self, input_path: str, strategy: str = "simple_cut", tts_text: Optional[str] = None, auto_caption: bool = False) -> str:
        """
        Process video based on strategy.
        """
        try:
            print(f"Processing video: {input_path} with strategy: {strategy}")
            clip = VideoFileClip(input_path)
            
            # Simple strategy: Cut first 10 seconds or speed up
            if strategy == "simple_cut":
                # Cut first 10 seconds (or half if shorter)
                duration = clip.duration
                start_time = min(10, duration / 2)
                final_clip = clip.subclipped(start_time, duration)
            
            elif strategy == "speed_up":
                # Speed up by 1.5x
                final_clip = clip.with_effects([vfx.MultiplySpeed(1.5)])
            
            elif strategy == "remix":
                # Speed up (Classic viral trick)
                final_clip = clip.with_effects([vfx.MultiplySpeed(1.2)])
            
            else:
                final_clip = clip

            # Add TTS if provided
            if tts_text:
                from app.services.tts import TTSService
                from moviepy import AudioFileClip, CompositeAudioClip
                
                tts_service = TTSService()
                # Generate audio
                audio_path = await tts_service.generate_audio(tts_text, filename=f"tts_{os.path.basename(input_path)}.mp3")
                
                tts_audio = AudioFileClip(audio_path)
                
                # Adjust original audio volume
                original_audio = final_clip.audio.with_volume_scaled(0.1) if final_clip.audio else None
                
                # Loop or cut TTS to match video? Or let video match TTS?
                # For now, let's just overlay TTS. If TTS is longer, video stops? No, usually video loops or we just cut TTS.
                # Let's keep it simple: Overlay TTS, trim TTS if longer than video.
                
                if tts_audio.duration > final_clip.duration:
                    tts_audio = tts_audio.subclipped(0, final_clip.duration)
                
                if original_audio:
                    final_audio = CompositeAudioClip([original_audio, tts_audio])
                else:
                    final_audio = tts_audio
                
                final_clip.audio = final_audio

            # Output filename
            filename = os.path.basename(input_path)
            name, ext = os.path.splitext(filename)
            output_filename = f"{name}_edited{ext}"
            output_file_path = os.path.join(self.output_path, output_filename)
            
            print(f"Writing to: {output_file_path}")
            final_clip.write_videofile(output_file_path, codec="libx264", audio_codec="aac")
            
            clip.close()
            final_clip.close()

            # Apply Auto Captions if requested
            if auto_caption:
                from app.services.captions import CaptionService
                caption_service = CaptionService()
                # We overwrite the output file with the captioned version
                # Or create a new one? Let's overwrite for simplicity in this flow, 
                # but ffmpeg cannot edit in place easily.
                
                captioned_path = output_file_path.replace(".mp4", "_captioned.mp4")
                await caption_service.generate_captions(output_file_path, captioned_path)
                
                # If successful, return the captioned path
                if os.path.exists(captioned_path):
                    return captioned_path
            
            return output_file_path

        except Exception as e:
            print(f"Error processing video: {e}")
            raise e

if __name__ == "__main__":
    # Test
    pass
