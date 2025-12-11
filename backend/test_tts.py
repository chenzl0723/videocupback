import asyncio
import edge_tts

async def test_tts():
    text = "Hello world"
    voice = "en-US-AriaNeural"
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save("test_tts.mp3")
    print("TTS success")

if __name__ == "__main__":
    try:
        asyncio.run(test_tts())
    except Exception as e:
        print(f"TTS failed: {e}")
