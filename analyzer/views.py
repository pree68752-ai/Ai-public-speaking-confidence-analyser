from django.shortcuts import render
from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status

from .audio_processor import AudioProcessor
from .video_processor import VideoProcessor
from .feedback_generator import FeedbackGenerator
from .gamification import GamificationManager
from .models import Session, UserProfile, Badge
from .serializers import SessionSerializer, UserProfileSerializer, UserSerializer, BadgeSerializer

import os
import uuid
import google.generativeai as genai

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)

CHATBOT_SYSTEM_PROMPT = """You are Coach AI, an expert public speaking coach.

When a user asks a question or shares speaking analysis results, respond using this EXACT structure:

Answer:
Explain the concept clearly and help the user improve their speaking skills.

Recommended Videos:
Provide 2 YouTube videos that help the user improve the topic.

Practice Exercises:
Give 2 short speaking exercises the user can practice.

Daily Speaking Task:
Provide 1 simple task the user should practice today.

Reading Practice Script:
Provide a 40–80 word paragraph that helps improve pronunciation, pacing, and confidence.

Speaking Tips:
• Tip 1
• Tip 2
• Tip 3

Keep responses motivating, practical, and easy to understand. it it should finally have AI Coach Chatbot

answers questions
explains results
recommends videos
gives exercises
gives daily speaking tasks
generates reading scripts

Voice Assistant
voice input
AI voice output
live coaching

Practice System
20 speaking exercises
reading scripts
improvement suggestions"""

# --- WEB VIEWS ---
def dashboard_page(request):
    return render(request, 'analyzer/dashboard.html')

def login_page(request):
    return render(request, 'analyzer/login.html')

def register_page(request):
    return render(request, 'analyzer/register.html')

def results_page(request, session_id):
    return render(request, 'analyzer/results.html', {'session_id': session_id})

def history_page(request):
    return render(request, 'analyzer/history.html')

def home_page(request):
    return render(request, 'analyzer/home.html')

def resources_page(request):
    return render(request, 'analyzer/resources.html')

def tutor_page(request):
    return render(request, 'analyzer/tutor.html')

def exercises_page(request):
    topics = [
        "Introduce yourself in 1 minute.",
        "Describe your biggest achievement.",
        "Talk about a challenge you overcame.",
        "Explain your favorite hobby.",
        "Describe your dream career.",
        "Talk about a leader you admire.",
        "Explain why communication skills are important.",
        "Describe a memorable experience in your life.",
        "Talk about a problem in society and how to solve it.",
        "Explain how technology impacts education.",
        "Describe a book that influenced you.",
        "Talk about teamwork and why it matters.",
        "Describe your biggest fear and how you overcome it.",
        "Explain the importance of confidence.",
        "Talk about a lesson you learned from failure.",
        "Describe a place you would like to visit.",
        "Talk about the importance of time management.",
        "Explain why public speaking is important.",
        "Describe a person who inspires you.",
        "Talk about your goals for the next 5 years."
    ]
    return render(request, 'analyzer/exercises.html', {'topics': topics})

def chatbot_page(request):
    return render(request, 'analyzer/chatbot.html')

# --- AUTH API ---
class RegisterView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email')
        if not username or not password:
            return Response({"error": "Missing credentials"}, status=400)
        if User.objects.filter(username=username).exists():
            return Response({"error": "Username taken"}, status=400)
        user = User.objects.create_user(username=username, password=password, email=email)
        UserProfile.objects.get_or_create(user=user)
        return Response({"message": "User created"}, status=201)

class LoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return Response({"message": "Logged in"})
        return Response({"error": "Invalid credentials"}, status=401)

class LogoutView(APIView):
    def post(self, request):
        logout(request)
        return Response({"message": "Logged out"})

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        badges = Badge.objects.filter(user=request.user)
        sessions = Session.objects.filter(user=request.user)
        avg_score = sessions.aggregate(models.Avg('overall_score'))['overall_score__avg'] or 0
        
        return Response({
            "user": UserSerializer(request.user).data,
            "profile": {
                **UserProfileSerializer(profile).data,
                "avg_score": round(avg_score, 1),
                "session_count": sessions.count()
            },
            "badges": BadgeSerializer(badges, many=True).data
        })

# --- CORE ANALYSIS API ---
class AnalyzeMediaView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        media_file = request.FILES.get('media')
        input_type = request.data.get('input_type', 'upload')
        if not media_file:
            return Response({"error": "No media file provided"}, status=400)

        # Save file temporarily
        ext = os.path.splitext(media_file.name)[1].lower()
        if not ext: ext = '.webm'
        filename = f"{uuid.uuid4()}{ext}"
        upload_path = os.path.join(settings.MEDIA_ROOT, 'uploads', filename)
        
        os.makedirs(os.path.dirname(upload_path), exist_ok=True)
        with open(upload_path, 'wb+') as destination:
            for chunk in media_file.chunks():
                destination.write(chunk)

        try:
            # 1. Process Audio
            audio_proc = AudioProcessor()
            results = audio_proc.process(upload_path)
            metrics = results['metrics']

            # 2. Process Video (if applicable)
            is_video = ext in ['.mp4', '.webm', '.mov', '.avi']
            eye_contact_score = 0
            if is_video:
                video_proc = VideoProcessor()
                video_results = video_proc.process(upload_path)
                eye_contact_score = video_results.get('eye_contact_score', 0)
            
            metrics['eye_contact_score'] = eye_contact_score

            # 3. Generate Feedback
            feedback_gen = FeedbackGenerator()
            feedback_data = feedback_gen.generate(metrics)

            # 4. Save Session
            session = Session.objects.create(
                user=request.user,
                duration=metrics['duration'],
                input_type=input_type,
                confidence_score=metrics['overall_score'], # using overall as proxy or specific
                pace_score=metrics['pace_score'],
                clarity_score=metrics['clarity_score'],
                filler_words=metrics['filler_count'],
                energy_score=metrics['energy_score'],
                eye_contact_score=eye_contact_score,
                overall_score=metrics['overall_score'],
                feedback=feedback_data['summary'],
                resource_links=feedback_data['resources']
            )

            # 5. Gamification
            print("Processing gamification...")
            gamify = GamificationManager(request.user)
            game_results = gamify.process_session(session)

            print("Analysis successful. Returning response.")
            return Response({
                "session_id": session.id,
                "metrics": metrics,
                "feedback": feedback_data,
                "gamification": game_results
            })
        except Exception as e:
            import traceback
            print(f"Error during analysis: {str(e)}")
            traceback.print_exc()
            return Response({"error": str(e)}, status=500)

class SessionListView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        sessions = Session.objects.filter(user=request.user).order_by('-timestamp')
        return Response(SessionSerializer(sessions, many=True).data)

class SessionDetailView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        try:
            session = Session.objects.get(pk=pk, user=request.user)
            return Response(SessionSerializer(session).data)
        except Session.DoesNotExist:
            return Response(status=404)


## --- CHATBOT API ---
class ChatbotView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_message = request.data.get('message', '').strip()

        if not user_message:
            return Response({"error": "No message provided."}, status=400)

        try:
            model = genai.GenerativeModel(
                model_name="gemini-2.5-flash-lite",
                system_instruction=CHATBOT_SYSTEM_PROMPT
            )

            response = model.generate_content(user_message)

            reply = response.text if hasattr(response, "text") else "Sorry, I couldn't generate a response."

            return Response({"reply": reply})

        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({"error": f"Gemini error: {str(e)}"}, status=500)