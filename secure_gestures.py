import cv2
import mediapipe as mp
import numpy as np
from gesture_security import GestureSecuritySystem, log_security_event

class SecureGestureRecognizer:
    def __init__(self):
        # Initialize MediaPipe Hand module
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        
        # Initialize security system
        self.security = GestureSecuritySystem()
        
        # Finger tip landmarks (thumb to pinky)
        self.finger_tips = [4, 8, 12, 16, 20]
        
        # Gesture sequence validation
        self.required_sequence = ["peace", "thumbs_up"]  # Example sequence
        self.current_sequence = []
        self.sequence_timeout = 10.0  # seconds
        self.sequence_start_time = None
        
    def detect_gesture(self, landmarks, frame_shape):
        """Detect specific gestures based on finger positions."""
        h, w = frame_shape[:2]
        lm_list = []
        
        # Get landmark positions
        for lm in landmarks.landmark:
            lm_list.append((int(lm.x * w), int(lm.y * h)))
            
        # Count raised fingers
        finger_count = 0
        
        # Thumb (special case)
        if lm_list[self.finger_tips[0]][0] > lm_list[self.finger_tips[0] - 1][0]:
            finger_count += 1
            
        # Other 4 fingers
        for tip in self.finger_tips[1:]:
            if lm_list[tip][1] < lm_list[tip - 2][1]:
                finger_count += 1
                
        # Detect specific gestures
        if finger_count == 2:
            # Check for peace sign (V shape)
            if (lm_list[8][1] < lm_list[6][1] and  # index up
                lm_list[12][1] < lm_list[10][1] and  # middle up
                lm_list[16][1] > lm_list[14][1] and  # ring down
                lm_list[20][1] > lm_list[18][1]):  # pinky down
                return "peace"
        elif finger_count == 1:
            # Check for thumbs up
            if (lm_list[4][1] < lm_list[3][1] and  # thumb up
                all(lm_list[tip][1] > lm_list[tip-2][1] for tip in self.finger_tips[1:])):  # others down
                return "thumbs_up"
        elif finger_count == 0:
            # Check for fist
            if all(lm_list[tip][1] > lm_list[tip-2][1] for tip in self.finger_tips):
                return "fist"
                
        return None
        
    def process_frame(self, frame, expected_user):
        """Process a single frame with security validation."""
        if frame is None:
            return frame, False, "Invalid frame"
            
        # Flip frame for natural interaction
        frame = cv2.flip(frame, 1)
        
        # Security validation
        security_ok, security_msg = self.security.validate_gesture_security(frame)
        if not security_ok:
            log_security_event("SECURITY_FAIL", expected_user, security_msg)
            return frame, False, security_msg
            
        # Process hand gestures
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb_frame)
        
        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                # Draw landmarks
                self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                
                # Detect gesture
                gesture = self.detect_gesture(hand_landmarks, frame.shape)
                if gesture:
                    self._update_gesture_sequence(gesture, expected_user)
                    
                # Draw security metrics
                metrics = self.security.get_security_metrics()
                y_pos = 30
                for key, value in metrics.items():
                    cv2.putText(frame, f"{key}: {value:.1f}", (10, y_pos),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    y_pos += 20
                    
        # Check if sequence is complete
        sequence_valid = self._validate_sequence()
        if sequence_valid:
            log_security_event("SEQUENCE_COMPLETE", expected_user, str(self.current_sequence))
            return frame, True, "Gesture sequence validated"
            
        return frame, False, "Awaiting complete gesture sequence"
        
    def _update_gesture_sequence(self, gesture, user_id):
        """Update the gesture sequence with timeout validation."""
        current_time = time.time()
        
        # Start new sequence if needed
        if not self.sequence_start_time:
            self.sequence_start_time = current_time
            self.current_sequence = []
            
        # Check for timeout
        if current_time - self.sequence_start_time > self.sequence_timeout:
            log_security_event("SEQUENCE_TIMEOUT", user_id, str(self.current_sequence))
            self.current_sequence = []
            self.sequence_start_time = current_time
            
        # Add gesture if it's different from the last one
        if not self.current_sequence or gesture != self.current_sequence[-1]:
            self.current_sequence.append(gesture)
            log_security_event("GESTURE_DETECTED", user_id, gesture)
            
    def _validate_sequence(self):
        """Check if the current gesture sequence matches the required sequence."""
        if len(self.current_sequence) != len(self.required_sequence):
            return False
            
        return self.current_sequence == self.required_sequence
        
    def start_session(self, expected_user):
        """Start a new gesture recognition session."""
        self.security.start_gesture_session(expected_user)
        self.current_sequence = []
        self.sequence_start_time = None
        log_security_event("SESSION_START", expected_user, "Starting new gesture session")