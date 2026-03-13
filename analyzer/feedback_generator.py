class FeedbackGenerator:
    def generate(self, metrics):
        """Generate feedback strings based on session metrics."""
        feedback = []
        tips = []
        resources = []

        # Pace Feedback
        wpm = metrics.get('wpm', 0)
        pace_score = metrics.get('pace_score', 0)
        if wpm > 160:
            feedback.append("You're speaking a bit too fast.")
            tips.append("Try to take deep breaths between sentences to naturally slow down.")
            resources.append({"title": "Mastering Your Speaking Pace", "url": "https://example.com/pace-guide"})
        elif wpm < 110:
            feedback.append("Your pace is quite slow.")
            tips.append("Try to inject more energy into your delivery to keep the audience engaged.")
        else:
            feedback.append("Your speaking pace is excellent and easy to follow.")

        # Filler Words
        fillers = metrics.get('filler_count', 0)
        if fillers > 10:
            feedback.append(f"You used {fillers} filler words. This can distract from your message.")
            tips.append("Practice using silence (pauses) instead of 'um' or 'uh' when gathering your thoughts.")
            resources.append({"title": "How to Stop Saying Um", "url": "https://example.com/filler-words"})
        elif fillers > 0:
            feedback.append(f"A few filler words detected ({fillers}). Great job keeping them low.")
        else:
            feedback.append("Incredible! No filler words detected.")

        # Energy & Pitch
        energy = metrics.get('energy_score', 0)
        pitch = metrics.get('pitch_score', 0)
        if energy < 40:
            feedback.append("Your voice volume seems a bit low or monotone.")
            tips.append("Try projecting your voice from your diaphragm.")
        if pitch < 30:
            feedback.append("Try to add more vocal variety (pitch changes) to emphasize key points.")

        # Clarity
        clarity = metrics.get('clarity_score', 0)
        if clarity < 70:
            feedback.append("Some words might have been unclear.")
            tips.append("Focus on over-enunciating your consonants for better articulation.")

        # Eye Contact (if available)
        eye_score = metrics.get('eye_contact_score')
        if eye_score is not None:
            if eye_score < 50:
                feedback.append("Eye contact could be improved.")
                tips.append("Try to look directly at the camera lens as if it's a person's eyes.")

        return {
            "summary": " ".join(feedback),
            "tips": tips,
            "resources": resources
        }
