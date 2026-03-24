import cv2
import numpy as np
import mediapipe as mp
import time
from datetime import datetime
from recognition import face_rec

class GestureSecuritySystem:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,  # Only track one hand to prevent multiple people voting
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_face = mp.solutions.face_detection
        self.face_detection = self.mp_face.FaceDetection(
            model_selection=1,
            min_detection_confidence=0.7
        )
        
        # Security settings
        self.FACE_CHECK_INTERVAL = 1.0  # seconds
        self.GESTURE_TIMEOUT = 5.0  # seconds
        self.MIN_GESTURE_COMPLEXITY = 3  # minimum number of direction changes
        self.REQUIRED_GESTURES = ["peace", "thumbs_up", "fist"]  # required gesture sequence
        
        # State tracking
        self.last_face_check = 0
        self.gesture_start_time = None
        self.expected_user = None
        self.gesture_history = []
        self.direction_changes = 0
        
    def verify_face(self, frame):
        """Verify that the face in frame matches the expected user."""
        if not self.expected_user:
            return False
            
        current_time = time.time()
        if current_time - self.last_face_check >= self.FACE_CHECK_INTERVAL:
            # Save frame temporarily for face recognition
            temp_path = "temp_verify.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Run face recognition
            recognized_name = face_rec(temp_path)
            
            # Clean up
            import os
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
            self.last_face_check = current_time
            return recognized_name and recognized_name.replace(' ', '_').lower() == self.expected_user.replace(' ', '_').lower()
            
        return True  # Skip check if too soon since last check
        
    def detect_face_and_hand(self, frame):
        """Detect both face and hand in the frame."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Face detection
        face_results = self.face_detection.process(rgb_frame)
        face_detected = face_results.detections is not None and len(face_results.detections) == 1
        
        # Hand detection
        hand_results = self.hands.process(rgb_frame)
        hand_detected = hand_results.multi_hand_landmarks is not None
        
        if hand_detected:
            # Track hand movement for complexity
            hand_landmarks = hand_results.multi_hand_landmarks[0]
            self._track_hand_movement(hand_landmarks)
            
        return face_detected, hand_detected, hand_results
        
    def _track_hand_movement(self, landmarks):
        """Track hand movement to ensure gesture complexity."""
        if not self.gesture_start_time:
            self.gesture_start_time = time.time()
            return
            
        # Get wrist position for movement tracking
        wrist = landmarks.landmark[self.mp_hands.HandLandmark.WRIST]
        current_pos = np.array([wrist.x, wrist.y])
        
        if len(self.gesture_history) > 0:
            # Calculate movement direction
            prev_pos = self.gesture_history[-1]
            movement = current_pos - prev_pos
            
            if len(self.gesture_history) > 1:
                # Check for direction change
                prev_movement = self.gesture_history[-1] - self.gesture_history[-2]
                angle_change = np.arctan2(movement[1], movement[0]) - np.arctan2(prev_movement[1], prev_movement[0])
                if abs(angle_change) > np.pi/4:  # 45 degree threshold
                    self.direction_changes += 1
                    
        self.gesture_history.append(current_pos)
        
        # Limit history length
        if len(self.gesture_history) > 30:
            self.gesture_history.pop(0)
            
    def validate_gesture_security(self, frame):
        """Main security validation method."""
        if not self.verify_face(frame):
            return False, "Face verification failed"
            
        face_detected, hand_detected, _ = self.detect_face_and_hand(frame)
        
        if not face_detected:
            return False, "No face detected"
            
        if not hand_detected:
            return False, "No hand detected"
            
        # Check timing constraints
        if self.gesture_start_time:
            elapsed_time = time.time() - self.gesture_start_time
            if elapsed_time > self.GESTURE_TIMEOUT:
                return False, "Gesture timeout - too slow"
                
        # Check movement complexity
        if self.direction_changes < self.MIN_GESTURE_COMPLEXITY:
            return False, "Gesture not complex enough"
            
        return True, "Gesture validated"
        
    def start_gesture_session(self, expected_user):
        """Start a new gesture verification session."""
        self.expected_user = expected_user
        self.gesture_start_time = time.time()
        self.gesture_history.clear()
        self.direction_changes = 0
        self.last_face_check = 0
        
    def get_security_metrics(self):
        """Get current security metrics for logging/debugging."""
        return {
            "direction_changes": self.direction_changes,
            "gesture_time": time.time() - self.gesture_start_time if self.gesture_start_time else 0,
            "history_length": len(self.gesture_history),
            "face_check_age": time.time() - self.last_face_check
        }

# Function to log security events
def log_security_event(event_type, user_id, details):
    """Log security-related events for audit."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"{timestamp} | {event_type} | {user_id} | {details}\n"
    
    with open("security_log.txt", "a") as f:
        f.write(log_entry)