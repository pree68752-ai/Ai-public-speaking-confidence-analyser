from analyzer.video_processor import VideoProcessor
import traceback

print("Testing VideoProcessor...")
try:
    processor = VideoProcessor()
    print("Initialized VideoProcessor.")
    result = processor.process('media/uploads/a7d1a17f-ede8-4d46-951e-3b497951932e.webm')
    print("Video analysis result:", result)
except Exception:
    traceback.print_exc()
