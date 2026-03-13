from datetime import date
from .models import UserProfile, Badge, Session

class GamificationManager:
    LEVELS = [
        (0, "Novice"),
        (500, "Apprentice"),
        (1500, "Orator"),
        (4000, "Expert"),
        (10000, "Master")
    ]

    def __init__(self, user):
        self.user = user
        self.profile, created = UserProfile.objects.get_or_create(user=user)

    def process_session(self, session):
        """Award XP and handle leveling/badges after a session."""
        # XP Calculation: Overall score * (multiplier based on duration)
        # 1 minute session with 90 score -> ~90 XP
        duration_minutes = session.duration / 60
        xp_earned = int(session.overall_score * (1 + duration_minutes * 0.1))
        
        self.profile.xp += xp_earned
        
        # Level check
        new_level = "Novice"
        for thresh, name in self.LEVELS:
            if self.profile.xp >= thresh:
                new_level = name
        
        old_level = self.profile.level
        self.profile.level = new_level
        
        # Streak logic
        today = date.today()
        if self.profile.last_session_date:
            delta = (today - self.profile.last_session_date).days
            if delta == 1:
                self.profile.current_streak += 1
            elif delta > 1:
                self.profile.current_streak = 1
        else:
            self.profile.current_streak = 1
        
        self.profile.last_session_date = today
        self.profile.save()

        # Badge Logic
        new_badges = []
        
        # First session
        if self.user.sessions.count() == 1:
            self._award_badge("First Session", "Completed your very first SpeakIQ session!", new_badges)
            
        # High Score
        if session.overall_score >= 90:
            self._award_badge("High Achiever", "Scored over 90 on a session!", new_badges)
            
        # Level Up
        if old_level != new_level:
            self._award_badge(f"Level Up: {new_level}", f"Reached the level of {new_level}!", new_badges)
            
        # Streak badges
        if self.profile.current_streak == 7:
            self._award_badge("7-Day Streak", "Stayed consistent for a full week!", new_badges)

        return {
            "xp_earned": xp_earned,
            "total_xp": self.profile.xp,
            "level": self.profile.level,
            "streak": self.profile.current_streak,
            "new_badges": new_badges
        }

    def _award_badge(self, name, description, collect_list):
        if not Badge.objects.filter(user=self.user, name=name).exists():
            Badge.objects.create(user=self.user, name=name, description=description)
            collect_list.append({"name": name, "description": description})
