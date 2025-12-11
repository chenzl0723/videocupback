import google.generativeai as genai
import os
from typing import Dict, Any, Optional
import json

class VideoAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            print("Warning: GEMINI_API_KEY not found.")
        else:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-pro-latest')

    async def analyze_video_content(self, video_path: str, video_title: str) -> Dict[str, Any]:
        """
        Uploads video to Gemini and generates an analysis.
        """
        if not self.api_key:
            return {"error": "API Key missing"}

        try:
            print(f"Uploading video: {video_path}...")
            video_file = genai.upload_file(path=video_path)
            
            # Wait for processing
            import time
            while video_file.state.name == "PROCESSING":
                print('.', end='')
                time.sleep(2)
                video_file = genai.get_file(video_file.name)
            
            if video_file.state.name == "FAILED":
                return {"error": "Video processing failed"}

            print(f"\nVideo processed. Generating analysis for: {video_title}")
            
            prompt = f"""
            Analyze this video titled "{video_title}".
            Provide the output in JSON format with the following keys:
            - summary: A brief summary of the video content.
            - highlights: A list of timestamps (start, end) and descriptions of key moments.
            - sentiment: The overall sentiment (Positive, Negative, Neutral) and explanation.
            - viral_factors: Why this video might be popular.
            - recreation_strategy: Suggestions for how to remix or recreate this video for TikTok/Shorts.
            """

            response = self.model.generate_content([video_file, prompt])
            
            # Clean up response text to ensure JSON parsing
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:-3]
            
            return json.loads(text)

        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    # Test
    pass
