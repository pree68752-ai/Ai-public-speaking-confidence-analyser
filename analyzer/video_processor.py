import cv2
import mediapipe as mp
import threading
import queue

class VideoProcessor:
    def __init__(self):
        self.face_mesh = None
        try:
            import mediapipe as mp
            mp_face_mesh = None
            if hasattr(mp, 'solutions') and hasattr(mp.solutions, 'face_mesh'):
                mp_face_mesh = mp.solutions.face_mesh
            else:
                try:
                    import mediapipe.python.solutions.face_mesh as fm
                    mp_face_mesh = fm
                except ImportError:
                    pass
            
            if mp_face_mesh:
                self.face_mesh = mp_face_mesh.FaceMesh(
                    static_image_mode=False,
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                )
        except Exception as e:
            print(f"Warning: MediaPipe initialization failed: {e}")

    def process(self, video_path):
        """Analyze video for eye contact proxy using a thread to prevent hanging."""
        print(f"Starting video processing for {video_path}")
        result_queue = queue.Queue()
        
        def worker():
            try:
                cap = cv2.VideoCapture(video_path)
                if not cap.isOpened():
                    print(f"Error: Could not open video {video_path}")
                    result_queue.put({"eye_contact_score": 0, "total_frames": 0, "analyzed_frames": 0})
                    return

                frame_count = 0
                contact_frames = 0
                total_analyzed = 0

                # Sample every 5th frame for performance, max 100 frames to analyze
                while cap.isOpened() and total_analyzed < 100:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    frame_count += 1
                    if frame_count % 5 != 0:
                        continue
                    
                    total_analyzed += 1
                    
                    if self.face_mesh:
                        # Convert to RGB
                        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        results = self.face_mesh.process(rgb_frame)

                        if results.multi_face_landmarks:
                            for face_landmarks in results.multi_face_landmarks:
                                if self._check_eye_contact(face_landmarks):
                                    contact_frames += 1
                    
                cap.release()
                
                score = (contact_frames / total_analyzed * 100) if total_analyzed > 0 else 0
                result_queue.put({
                    "eye_contact_score": round(score, 2),
                    "total_frames": frame_count,
                    "analyzed_frames": total_analyzed
                })
            except Exception as e:
                print(f"Error in video worker thread: {e}")
                result_queue.put({"eye_contact_score": 0, "total_frames": 0, "analyzed_frames": 0, "error": str(e)})

        # Start background thread
        thread = threading.Thread(target=worker)
        thread.daemon = True
        thread.start()
        
        # Wait with timeout
        thread.join(timeout=10.0)
        
        if thread.is_alive():
            print("Warning: Video processing timed out after 10 seconds. Return partial/empty score.")
            return {"eye_contact_score": 0, "total_frames": 0, "analyzed_frames": 0, "timeout": True}
            
        return result_queue.get() if not result_queue.empty() else {"eye_contact_score": 0}

    def _check_eye_contact(self, landmarks):
        try:
            nose = landmarks.landmark[1]
            left_iris = landmarks.landmark[468]
            right_iris = landmarks.landmark[473]
            avg_iris_x = (left_iris.x + right_iris.x) / 2
            is_looking = abs(avg_iris_x - nose.x) < 0.05
            return is_looking
        except:
            return False

    def __del__(self):
        if hasattr(self, 'face_mesh') and self.face_mesh:
            self.face_mesh.close()
