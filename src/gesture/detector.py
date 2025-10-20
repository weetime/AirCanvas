"""
Hand gesture detector using MediaPipe for real-time hand tracking.
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import List, Tuple, Optional


class HandDetector:
    """Hand gesture detector using MediaPipe."""
    
    def __init__(self, 
                 static_image_mode: bool = False,
                 max_num_hands: int = 2,
                 min_detection_confidence: float = 0.7,
                 min_tracking_confidence: float = 0.5):
        """
        Initialize the hand detector.
        
        Args:
            static_image_mode: Whether to treat input images as static.
            max_num_hands: Maximum number of hands to detect.
            min_detection_confidence: Minimum confidence for hand detection.
            min_tracking_confidence: Minimum confidence for hand tracking.
        """
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        
        # Hand landmark indices
        self.THUMB_TIP = 4
        self.INDEX_FINGER_TIP = 8
        self.MIDDLE_FINGER_TIP = 12
        self.RING_FINGER_TIP = 16
        self.PINKY_TIP = 20
        
        self.THUMB_MCP = 3
        self.INDEX_FINGER_MCP = 5
        self.MIDDLE_FINGER_MCP = 9
        self.RING_FINGER_MCP = 13
        self.PINKY_MCP = 17
        
        self.WRIST = 0
        
    def detect_hands(self, image: np.ndarray) -> Tuple[np.ndarray, List]:
        """
        Detect hands in the given image.
        
        Args:
            image: Input image in BGR format.
            
        Returns:
            Tuple of (annotated_image, hand_landmarks_list)
        """
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Process the image
        results = self.hands.process(rgb_image)
        
        # Draw hand landmarks
        annotated_image = image.copy()
        hand_landmarks_list = []
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw landmarks
                self.mp_drawing.draw_landmarks(
                    annotated_image,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
                
                # Convert landmarks to numpy array
                landmarks = []
                for landmark in hand_landmarks.landmark:
                    landmarks.append([landmark.x, landmark.y, landmark.z])
                hand_landmarks_list.append(np.array(landmarks))
        
        return annotated_image, hand_landmarks_list
    
    def get_finger_positions(self, landmarks: np.ndarray) -> dict:
        """
        Get finger tip positions from hand landmarks.
        
        Args:
            landmarks: Hand landmarks array.
            
        Returns:
            Dictionary with finger positions.
        """
        h, w = landmarks.shape[0], landmarks.shape[1] if len(landmarks.shape) > 1 else 1
        
        positions = {
            'thumb': landmarks[self.THUMB_TIP] if len(landmarks) > self.THUMB_TIP else None,
            'index': landmarks[self.INDEX_FINGER_TIP] if len(landmarks) > self.INDEX_FINGER_TIP else None,
            'middle': landmarks[self.MIDDLE_FINGER_TIP] if len(landmarks) > self.MIDDLE_FINGER_TIP else None,
            'ring': landmarks[self.RING_FINGER_TIP] if len(landmarks) > self.RING_FINGER_TIP else None,
            'pinky': landmarks[self.PINKY_TIP] if len(landmarks) > self.PINKY_TIP else None,
            'wrist': landmarks[self.WRIST] if len(landmarks) > self.WRIST else None
        }
        
        return positions
    
    def is_finger_extended(self, landmarks: np.ndarray, finger_index: int) -> bool:
        """
        Check if a finger is extended.
        
        Args:
            landmarks: Hand landmarks array.
            finger_index: Index of the finger to check.
            
        Returns:
            True if finger is extended, False otherwise.
        """
        if finger_index == 0:  # Thumb
            # For thumb, check if tip is to the right of MCP (for right hand)
            return landmarks[self.THUMB_TIP][0] > landmarks[self.THUMB_MCP][0]
        else:
            # For other fingers, check if tip is above MCP
            finger_tips = [self.INDEX_FINGER_TIP, self.MIDDLE_FINGER_TIP, 
                          self.RING_FINGER_TIP, self.PINKY_TIP]
            finger_mcps = [self.INDEX_FINGER_MCP, self.MIDDLE_FINGER_MCP,
                          self.RING_FINGER_MCP, self.PINKY_MCP]
            
            tip_idx = finger_tips[finger_index - 1]
            mcp_idx = finger_mcps[finger_index - 1]
            
            return landmarks[tip_idx][1] < landmarks[mcp_idx][1]
    
    def get_hand_center(self, landmarks: np.ndarray) -> Tuple[float, float]:
        """
        Get the center point of the hand.
        
        Args:
            landmarks: Hand landmarks array.
            
        Returns:
            Tuple of (x, y) coordinates of hand center.
        """
        # Use wrist as hand center
        return landmarks[self.WRIST][0], landmarks[self.WRIST][1]
    
    def calculate_distance(self, point1: np.ndarray, point2: np.ndarray) -> float:
        """
        Calculate Euclidean distance between two points.
        
        Args:
            point1: First point.
            point2: Second point.
            
        Returns:
            Distance between the points.
        """
        return np.sqrt(np.sum((point1 - point2) ** 2))
    
    def release(self):
        """Release resources."""
        if hasattr(self, 'hands'):
            self.hands.close()
