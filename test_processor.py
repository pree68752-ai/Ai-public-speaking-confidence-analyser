import os
import sys

# Add current directory to path
sys.path.append(os.getcwd())

from analyzer.audio_processor import AudioProcessor

import traceback

def test_processor():
    try:
        processor = AudioProcessor(model_size="tiny") # Use tiny for faster testing
        print("Processor initialized.")
        
        # Use one of the real files found in media/uploads
        sample_file = os.path.join("media", "uploads", "a7d1a17f-ede8-4d46-951e-3b497951932e.webm")
        if os.path.exists(sample_file):
            print(f"Analyzing {sample_file}...")
            results = processor.process(sample_file)
            print("Results:", results)
        else:
            print(f"File not found: {sample_file}")
    except Exception:
        traceback.print_exc()

if __name__ == "__main__":
    test_processor()
