import librosa
import numpy as np

print("Loading audio...")
y, sr = librosa.load("media/uploads/a7d1a17f-ede8-4d46-951e-3b497951932e.webm")

print("Processing spectral centroid...")
sample_dur = 30
y_sample = y[:int(sample_dur * sr)]

centroid = librosa.feature.spectral_centroid(y=y_sample, sr=sr)[0]

vocal_variety = np.std(centroid)
pitch_score = min(100, max(0, (vocal_variety / 400) * 100))

print("Pitch score:", pitch_score)
