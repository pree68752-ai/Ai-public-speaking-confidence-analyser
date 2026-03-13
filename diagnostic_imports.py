import time
import os

def test_imports():
    try:
        print("Forcing CPU-only mode...")
        os.environ["CUDA_VISIBLE_DEVICES"] = "-1" # or ""
        
        print("Testing import torch...")
        start = time.time()
        import torch
        print(f"Torch imported in {time.time() - start:.2f}s")
        
        print("Testing torch.cuda.is_available()...")
        start = time.time()
        # This sometimes hangs on Windows with driver issues
        cuda_available = torch.cuda.is_available()
        print(f"CUDA available: {cuda_available} (checked in {time.time() - start:.2f}s)")
        
        print("Testing import whisper...")
        start = time.time()
        import whisper
        print(f"Whisper imported in {time.time() - start:.2f}s")
        
        print("Testing import librosa...")
        start = time.time()
        import librosa
        print(f"Librosa imported in {time.time() - start:.2f}s")
        
    except Exception as e:
        print(f"Error during diagnostic: {e}")

if __name__ == "__main__":
    test_imports()
