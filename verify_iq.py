import os
import django
import sys

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pspeak_project.settings')
django.setup()

from django.contrib.auth.models import User
from analyzer.audio_processor import AudioProcessor
from analyzer.video_processor import VideoProcessor
from analyzer.gamification import GamificationManager
from analyzer.models import Session

def verify_backend():
    print("--- SpeakIQ Backend Verification ---")
    
    # 1. Create or get test user
    user, created = User.objects.get_or_create(username='verify_tester')
    if created: user.set_password('pass123'); user.save()
    print(f"User: {user.username} (Created: {created})")

    # 2. Mock a result or use a real file
    sample_file = os.path.join("media", "uploads", "a7d1a17f-ede8-4d46-951e-3b497951932e.webm")
    if not os.path.exists(sample_file):
        print(f"Skipping processing, file not found: {sample_file}")
        return

    print("Testing Audio & Video Processors...")
    a_proc = AudioProcessor(model_size="tiny")
    v_proc = VideoProcessor()
    
    a_results = a_proc.process(sample_file)
    v_results = v_proc.process(sample_file)
    
    metrics = a_results['metrics']
    metrics['eye_contact_score'] = v_results['eye_contact_score']
    
    print(f"Metrics: {metrics}")

    # 3. Test Session & Gamification
    print("Testing Gamification...")
    session = Session.objects.create(
        user=user,
        duration=metrics['duration'],
        input_type='live_video',
        overall_score=metrics['overall_score'],
        pace_score=metrics['pace_score'],
        clarity_score=metrics['clarity_score']
    )
    
    gm = GamificationManager(user)
    game_data = gm.process_session(session)
    print(f"Gamification Results: {game_data}")
    
    print("\n✅ Backend Verification Successful!")

if __name__ == "__main__":
    verify_backend()
