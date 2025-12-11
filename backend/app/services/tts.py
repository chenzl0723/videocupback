import edge_tts
import os

class TTSService:
    def __init__(self, output_path: str = "temp_audio"):
        self.output_path = output_path
        if not os.path.exists(output_path):
            os.makedirs(output_path)

    async def generate_audio(self, text: str, voice: str = "en-US-AriaNeural", filename: str = "tts_output.mp3") -> str:
        """
        Generates audio file from text using Edge TTS.
        Falls back to silent audio if TTS fails.
        """
        output_file = os.path.join(self.output_path, filename)
        
        try:
            print(f"Generating TTS for: {text[:20]}...")
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_file)
            return output_file
        except Exception as e:
            print(f"Edge TTS failed: {e}. Using fallback silent audio.")
            # Fallback: Create a 3-second silent audio clip
            # We need to use moviepy or just create a simple file.
            # Since we are in an async function and importing moviepy might be slow/blocking,
            # let's try to handle it carefully.
            
            # For simplicity, let's just return None or raise, BUT the editor expects a file.
            # Let's create a dummy file.
            # For simplicity, let's just return None or raise, BUT the editor expects a file.
            # Let's create a dummy file.
            from moviepy import AudioArrayClip
            import numpy as np
            
            # 3 seconds of silence, stereo
            duration = 3
            fps = 44100
            silence = np.zeros((int(duration * fps), 2))
            clip = AudioArrayClip(silence, fps=fps)
            clip.write_audiofile(output_file, fps=fps, logger=None)
            
            return output_file

if __name__ == "__main__":
    import asyncio
    service = TTSService()
    asyncio.run(service.generate_audio("Hello, this is a test of the emergency broadcast system."))
