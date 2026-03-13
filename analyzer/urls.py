from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('dashboard/', views.dashboard_page, name='dashboard'),
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),
    path('results/<int:session_id>/', views.results_page, name='results'),
    path('history/', views.history_page, name='history'),

    # New Features
    path('', views.home_page, name='home'),
    path('resources/', views.resources_page, name='resources'),
    path('tutor/', views.tutor_page, name='tutor'),
    path('exercises/', views.exercises_page, name='exercises'),
    path('chatbot/', views.chatbot_page, name='chatbot'),

    # Auth API
    path('api/auth/register/', views.RegisterView.as_view(), name='api_register'),
    path('api/auth/login/', views.LoginView.as_view(), name='api_login'),
    path('api/auth/logout/', views.LogoutView.as_view(), name='api_logout'),
    path('api/auth/profile/', views.UserProfileView.as_view(), name='api_profile'),

    # Analysis API
    path('api/analyze/', views.AnalyzeMediaView.as_view(), name='api_analyze'),
    
    # Session API
    path('api/sessions/', views.SessionListView.as_view(), name='api_sessions'),
    path('api/sessions/<int:pk>/', views.SessionDetailView.as_view(), name='api_session_detail'),

    # Chatbot API
    path('api/chatbot/', views.ChatbotView.as_view(), name='api_chatbot'),
]
