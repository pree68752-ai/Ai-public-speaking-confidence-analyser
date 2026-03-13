# SpeakIQ

SpeakIQ is an AI-powered public speaking coach that analyzes both audio and video inputs using advanced AI models (Whisper, Librosa, MediaPipe, Gemini) to provide detailed, actionable feedback across multiple metrics like pacing, clarity, filler words, energy, and eye contact.

## Features
- **Audio Analysis**: Transcribes speech, counts filler words, and calculates Words Per Minute (WPM), clarity, pacing, pitch variation, and vocal energy.
- **Video Analysis**: Tracks eye contact using facial landmarks.
- **Interactive Practice**: Record yourself reading tailored scripts and get instant, live mini-results.
- **AI Coach Chatbot**: Converse with an AI coach (powered by Gemini) via text or voice, receiving structured advice, YouTube video recommendations, and custom exercises.
- **Gamification**: Earn XP, level up, and maintain streaks to build consistent practice habits.

## Prerequisites
- Python 3.9+
- [FFmpeg](https://ffmpeg.org/download.html) (required for audio processing)

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd pspeak
   ```

2. **Create a virtual environment and load it**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**
   Create a `.env` file in the root directory and add your Google Gemini API key:
   ```env
   GEMINI_API_KEY=your_actual_api_key_here
   ```

5. **Run Migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Start the Development Server**
   ```bash
   python manage.py runserver
   ```
   Navigate to `localhost:8000` or `127.0.0.1:8000` to start using SpeakIQ!
