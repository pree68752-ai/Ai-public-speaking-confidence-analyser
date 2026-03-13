import os
import uuid
import re
import sys

class AudioProcessor:
    def __init__(self, model_size="tiny"):
        self.model_size = model_size
        self.model = None
        self.filler_words = ["um", "uh", "like", "you know", "mean", "actually", "basically"]
        self._setup_ffmpeg()

    def _setup_ffmpeg(self):
        try:
            import imageio_ffmpeg
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            print(f"DEBUG: Found ffmpeg at {ffmpeg_exe}")
            # Set for pydub
            from pydub import AudioSegment
            AudioSegment.converter = ffmpeg_exe
            
            # Add to PATH for whisper (which calls ffmpeg as a subprocess)
            ffmpeg_dir = os.path.dirname(ffmpeg_exe)
            if ffmpeg_dir and ffmpeg_dir not in os.environ["PATH"]:
                print(f"Adding ffmpeg to PATH: {ffmpeg_dir}")
                os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ["PATH"]
            
            # Verify it works
            import subprocess
            res = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
            print(f"DEBUG: ffmpeg -version output starts with: {res.stdout[:50]}")
        except ImportError:
            print("imageio-ffmpeg not found. Please install it.")
        except Exception as e:
            print(f"Error setting up ffmpeg: {e}")

    def _ensure_model(self):
        if self.model is None:
            try:
                import whisper
                print(f"Loading Whisper model: {self.model_size}...")
                self.model = whisper.load_model(self.model_size)
                print("Model loaded successfully.")
            except ImportError as e:
                print(f"Whisper import failed: {e}")
                raise ImportError(f"Whisper is not installed or failed to import: {e}")
            except Exception as e:
                print(f"Error loading model: {e}")
                raise e

    def process(self, audio_path):
        import numpy as np
        import librosa
        print("Ensuring model...")
        self._ensure_model()
        
        try:
            print(f"Starting Whisper transcription for {audio_path}...")
            # 1. Transcription with timestamps
            result = self.model.transcribe(audio_path, verbose=False)
            print("Transcription complete.")
            text = result['text'].strip()
            segments = result['segments']
        except Exception as e:
            print(f"CRITICAL ERROR during transcription: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            raise
        
        # Load audio for advanced analysis
        y, sr = librosa.load(audio_path)
        duration = librosa.get_duration(y=y, sr=sr)

        try:
            print("Calculating duration and pace...")
            # 2. Pace Calculation (Score 0-100)
            # Optimal speaking rate is 120-160 WPM
            word_count = len(text.split())
            wpm = (word_count / duration) * 60 if duration > 0 else 0
            
            # Pace Score logic
            if 130 <= wpm <= 150:
                pace_score = 100
            elif wpm < 130:
                pace_score = max(0, 100 - (130 - wpm) * 0.8)
            else:
                pace_score = max(0, 100 - (wpm - 150) * 0.8)
        except Exception:
            print("Error during pace calculation")
            wpm = 0
            pace_score = 0

        print("Searching for filler words...")
        # 3. Filler Word Detection
        filler_count = 0
        found_fillers = []
        for filler in self.filler_words:
            matches = re.findall(rf"\b{filler}\b", text, re.IGNORECASE)
            if matches:
                filler_count += len(matches)
                found_fillers.append(filler)

        print("Detecting pauses...")
        # 4. Pause Detection
        pauses = self._detect_pauses(audio_path)
        
        print("Calculating clarity score...")
        # 5. Clarity and Articulation
        # Whisper logprobs are usually -1 to 0 (higher is better)
        avg_logprob = np.mean([s['avg_logprob'] for s in segments]) if segments else -1.0
        clarity_score = min(100, max(0, (avg_logprob + 1.5) * 66)) # Normalizing roughly

        print("Analyzing energy (voice intensity)...")
        # 6. Energy Score (RMS)
        rms = librosa.feature.rms(y=y)[0]
        avg_energy = np.mean(rms)
        # Normalize energy score (arbitrary scaling based on typical levels)
        energy_score = min(100, max(0, avg_energy * 1000))

        print("Analyzing pitch variation (vocal variety)...")
        # 7. Vocal Variety (Expressiveness) - High Speed Spectral Analysis
        # Note: Using Spectral Centroid as a high-performance proxy for pitch variation/expressiveness.
        # It correlates very well with pitch movement and is MUCH faster than piptrack/YIN.
        try:
            # Analyze a representative sample (up to 30s is plenty for expressiveness)
            sample_dur = 30
            y_sample = y[:int(sample_dur * sr)]
            
            # Compute Spectral Centroid (near-instantaneous)
            # This captures the "brightness" and movement of the voice
            centroid = librosa.feature.spectral_centroid(y=y_sample, sr=sr)[0]
            
            if centroid.size > 0:
                # Calculate variation in the centroid (how much the voice "moves")
                vocal_variety = np.std(centroid)
                # Normalize score (human voice centroid std typically 200-800 for speaking)
                pitch_score = min(100, max(0, (vocal_variety / 400) * 100))
            else:
                pitch_score = 0
        except Exception as e:
            print(f"Warning: Vocal variety analysis fallback: {e}")
            pitch_score = 0

        # Overall Confidence Score (Weighted average)
        overall_score = (pace_score * 0.2 + clarity_score * 0.3 + energy_score * 0.2 + pitch_score * 0.2 + (max(0, 100 - filler_count*5)) * 0.1)

        return {
            "transcript": text,
            "metrics": {
                "wpm": round(wpm, 2),
                "pace_score": round(pace_score, 2),
                "filler_count": filler_count,
                "filler_words": found_fillers,
                "pause_count": len(pauses),
                "pauses": pauses,
                "clarity_score": round(clarity_score, 2),
                "energy_score": round(energy_score, 2),
                "pitch_score": round(pitch_score, 2),
                "duration": round(duration, 2),
                "overall_score": round(overall_score, 2)
            }
        }

    def _detect_pauses(self, audio_path, min_pause_len=1000, silence_thresh=-40):
        # ... stays the same logic
        from pydub import AudioSegment
        from pydub.silence import detect_silence
        try:
            audio = AudioSegment.from_file(audio_path)
            pauses = detect_silence(audio, min_silence_len=min_pause_len, silence_thresh=silence_thresh)
            return [[p[0]/1000, p[1]/1000] for p in pauses]
        except:
            return []

# Example Usage:
# processor = AudioProcessor()
# results = processor.process("path/to/audio.mp3")
