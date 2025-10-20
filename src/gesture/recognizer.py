"""
Hand gesture recognizer for identifying specific gestures.
"""

import numpy as np
from typing import List, Tuple, Optional, Dict
from enum import Enum
from .detector import HandDetector


class GestureType(Enum):
    """Enumeration of supported gesture types."""
    NONE = "none"
    POINT = "point"  # Single finger pointing
    CLICK = "click"  # Single finger tap
    SWIPE_LEFT = "swipe_left"
    SWIPE_RIGHT = "swipe_right"
    SWIPE_UP = "swipe_up"
    SWIPE_DOWN = "swipe_down"
    FIST = "fist"  # Closed hand
    OPEN_PALM = "open_palm"  # Open hand
    TWO_FINGER_POINT = "two_finger_point"
    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"


class GestureRecognizer:
    """Recognizes hand gestures from hand landmarks."""
    
    def __init__(self, 
                 swipe_threshold: float = 0.1,
                 click_threshold: float = 0.05,
                 gesture_hold_time: float = 0.3):
        """
        Initialize the gesture recognizer.
        
        Args:
            swipe_threshold: Minimum distance for swipe detection.
            click_threshold: Maximum distance for click detection.
            gesture_hold_time: Time to hold gesture before recognition.
        """
        self.swipe_threshold = swipe_threshold
        self.click_threshold = click_threshold
        self.gesture_hold_time = gesture_hold_time
        
        # Gesture state tracking
        self.previous_landmarks = None
        self.gesture_start_time = 0
        self.current_gesture = GestureType.NONE
        self.gesture_history = []
        self.max_history_length = 10
        
        # Movement tracking for swipe detection
        self.movement_history = []
        self.max_movement_history = 5
        
    def recognize_gesture(self, landmarks: np.ndarray, timestamp: float) -> GestureType:
        """
        Recognize gesture from hand landmarks.
        
        Args:
            landmarks: Hand landmarks array.
            timestamp: Current timestamp.
            
        Returns:
            Recognized gesture type.
        """
        if landmarks is None or len(landmarks) == 0:
            return GestureType.NONE
        
        # Update movement history
        self._update_movement_history(landmarks, timestamp)
        
        # Detect static gestures first
        static_gesture = self._detect_static_gesture(landmarks)
        
        # Detect dynamic gestures
        dynamic_gesture = self._detect_dynamic_gesture(landmarks, timestamp)
        
        # Combine gesture detection results
        final_gesture = self._combine_gestures(static_gesture, dynamic_gesture, timestamp)
        
        # Update previous landmarks
        self.previous_landmarks = landmarks.copy()
        
        return final_gesture
    
    def _detect_static_gesture(self, landmarks: np.ndarray) -> GestureType:
        """
        Detect static gestures based on finger positions.
        
        Args:
            landmarks: Hand landmarks array.
            
        Returns:
            Detected static gesture.
        """
        # Count extended fingers
        extended_fingers = self._count_extended_fingers(landmarks)
        
        if extended_fingers == 0:
            return GestureType.FIST
        elif extended_fingers == 1:
            # Check which finger is extended
            if self._is_finger_extended(landmarks, 1):  # Index finger
                return GestureType.POINT
            elif self._is_finger_extended(landmarks, 0):  # Thumb
                return GestureType.THUMBS_UP
        elif extended_fingers == 2:
            # Check for two-finger point
            if (self._is_finger_extended(landmarks, 1) and 
                self._is_finger_extended(landmarks, 2)):
                return GestureType.TWO_FINGER_POINT
        elif extended_fingers >= 4:
            return GestureType.OPEN_PALM
        
        return GestureType.NONE
    
    def _detect_dynamic_gesture(self, landmarks: np.ndarray, timestamp: float) -> GestureType:
        """
        Detect dynamic gestures based on hand movement.
        
        Args:
            landmarks: Hand landmarks array.
            timestamp: Current timestamp.
            
        Returns:
            Detected dynamic gesture.
        """
        if len(self.movement_history) < 2:
            return GestureType.NONE
        
        # Calculate movement direction and distance
        movement_vector = self._calculate_movement_vector()
        
        if movement_vector is None:
            return GestureType.NONE
        
        direction, distance = movement_vector
        
        # Check for swipe gestures
        if distance > self.swipe_threshold:
            if direction == "left":
                return GestureType.SWIPE_LEFT
            elif direction == "right":
                return GestureType.SWIPE_RIGHT
            elif direction == "up":
                return GestureType.SWIPE_UP
            elif direction == "down":
                return GestureType.SWIPE_DOWN
        
        # Check for click gesture (small movement)
        if distance < self.click_threshold and self._is_click_gesture(landmarks):
            return GestureType.CLICK
        
        return GestureType.NONE
    
    def _count_extended_fingers(self, landmarks: np.ndarray) -> int:
        """
        Count the number of extended fingers.
        
        Args:
            landmarks: Hand landmarks array.
            
        Returns:
            Number of extended fingers.
        """
        count = 0
        for i in range(5):  # 5 fingers
            if self._is_finger_extended(landmarks, i):
                count += 1
        return count
    
    def _is_finger_extended(self, landmarks: np.ndarray, finger_index: int) -> bool:
        """
        Check if a specific finger is extended.
        
        Args:
            landmarks: Hand landmarks array.
            finger_index: Index of the finger (0=thumb, 1=index, etc.).
            
        Returns:
            True if finger is extended.
        """
        # Finger tip and MCP indices
        finger_tips = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky
        finger_mcps = [3, 5, 9, 13, 17]   # Corresponding MCP joints
        
        if finger_index >= len(finger_tips):
            return False
        
        tip_idx = finger_tips[finger_index]
        mcp_idx = finger_mcps[finger_index]
        
        if finger_index == 0:  # Thumb
            # For thumb, check horizontal position
            return landmarks[tip_idx][0] > landmarks[mcp_idx][0]
        else:
            # For other fingers, check vertical position
            return landmarks[tip_idx][1] < landmarks[mcp_idx][1]
    
    def _update_movement_history(self, landmarks: np.ndarray, timestamp: float):
        """
        Update movement history for gesture tracking.
        
        Args:
            landmarks: Hand landmarks array.
            timestamp: Current timestamp.
        """
        # Use wrist position as reference point
        wrist_pos = landmarks[0]  # Wrist is at index 0
        
        self.movement_history.append({
            'position': wrist_pos,
            'timestamp': timestamp
        })
        
        # Keep only recent history
        if len(self.movement_history) > self.max_movement_history:
            self.movement_history.pop(0)
    
    def _calculate_movement_vector(self) -> Optional[Tuple[str, float]]:
        """
        Calculate movement direction and distance.
        
        Returns:
            Tuple of (direction, distance) or None if insufficient data.
        """
        if len(self.movement_history) < 2:
            return None
        
        start_pos = self.movement_history[0]['position']
        end_pos = self.movement_history[-1]['position']
        
        # Calculate displacement
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        
        # Calculate distance
        distance = np.sqrt(dx**2 + dy**2)
        
        # Determine direction
        if abs(dx) > abs(dy):
            direction = "right" if dx > 0 else "left"
        else:
            direction = "down" if dy > 0 else "up"
        
        return direction, distance
    
    def _is_click_gesture(self, landmarks: np.ndarray) -> bool:
        """
        Check if current gesture is a click.
        
        Args:
            landmarks: Hand landmarks array.
            
        Returns:
            True if gesture is a click.
        """
        # Click gesture: index finger extended, other fingers closed
        return (self._is_finger_extended(landmarks, 1) and  # Index finger
                not self._is_finger_extended(landmarks, 2) and  # Middle finger
                not self._is_finger_extended(landmarks, 3) and  # Ring finger
                not self._is_finger_extended(landmarks, 4))    # Pinky
    
    def _combine_gestures(self, static_gesture: GestureType, 
                         dynamic_gesture: GestureType, 
                         timestamp: float) -> GestureType:
        """
        Combine static and dynamic gesture detection results.
        
        Args:
            static_gesture: Detected static gesture.
            dynamic_gesture: Detected dynamic gesture.
            timestamp: Current timestamp.
            
        Returns:
            Final gesture type.
        """
        # Prioritize dynamic gestures over static ones
        if dynamic_gesture != GestureType.NONE:
            return dynamic_gesture
        
        # For static gestures, require hold time
        if static_gesture != GestureType.NONE:
            if self.current_gesture == static_gesture:
                # Same gesture, check hold time
                if timestamp - self.gesture_start_time >= self.gesture_hold_time:
                    return static_gesture
            else:
                # New gesture, reset timer
                self.current_gesture = static_gesture
                self.gesture_start_time = timestamp
        
        return GestureType.NONE
    
    def get_gesture_confidence(self, gesture: GestureType) -> float:
        """
        Get confidence score for a recognized gesture.
        
        Args:
            gesture: Recognized gesture type.
            
        Returns:
            Confidence score between 0 and 1.
        """
        # Simple confidence based on gesture history
        if gesture == GestureType.NONE:
            return 0.0
        
        # Count occurrences in recent history
        recent_gestures = self.gesture_history[-5:] if len(self.gesture_history) >= 5 else self.gesture_history
        count = recent_gestures.count(gesture)
        
        return min(count / len(recent_gestures), 1.0) if recent_gestures else 0.0
    
    def reset(self):
        """Reset gesture recognition state."""
        self.previous_landmarks = None
        self.gesture_start_time = 0
        self.current_gesture = GestureType.NONE
        self.gesture_history = []
        self.movement_history = []
