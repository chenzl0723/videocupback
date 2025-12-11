from typing import Dict, Any
import json

class MockVideoAnalyzer:
    async def analyze_video_content(self, video_path: str, video_title: str) -> Dict[str, Any]:
        return {
            "summary": f"This is a mock summary for {video_title}.",
            "highlights": [{"start": "00:00", "end": "00:10", "description": "Intro"}],
            "sentiment": "Positive",
            "viral_factors": "Cute animals",
            "recreation_strategy": "Add upbeat music"
        }
