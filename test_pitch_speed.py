import librosa
import numpy as np
import time

def test_pitch():
    print("Loading test audio...")
    # Load 10 seconds of random noise or a real file if available
    sr = 22050
    y = np.random.uniform(-1, 1, sr * 10) 
    
    print("Testing piptrack with optimized params...")
    start = time.time()
    pitches, magnitudes = librosa.piptrack(y=y, sr=sr, n_fft=1024, hop_length=512, fmin=75, fmax=300)
    end = time.time()
    print(f"piptrack took: {end - start:.2f}s")

    print("Testing spectral centroid as fallback...")
    start = time.time()
    cent = librosa.feature.spectral_centroid(y=y, sr=sr)
    end = time.time()
    print(f"spectral_centroid took: {end - start:.2f}s")

if __name__ == "__main__":
    test_pitch()
