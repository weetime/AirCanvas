"""
AirCanvas - Main application for gesture-controlled browser interaction.
"""

import cv2
import time
import logging
import argparse
import os
import sys
from typing import Optional
from pathlib import Path

# Add src directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gesture import HandDetector, GestureRecognizer, GestureType
from browser import BrowserController, ActionRegistry, GestureActionMapper


class AirCanvas:
    """Main AirCanvas application class."""
    
    def __init__(self, 
                 camera_index: int = 0,
                 headless: bool = False,
                 debug: bool = False):
        """
        Initialize AirCanvas application.
        
        Args:
            camera_index: Camera device index.
            headless: Whether to run browser in headless mode.
            debug: Enable debug mode with verbose logging.
        """
        self.camera_index = camera_index
        self.headless = headless
        self.debug = debug
        
        # Initialize components
        self.hand_detector: Optional[HandDetector] = None
        self.gesture_recognizer: Optional[GestureRecognizer] = None
        self.browser_controller: Optional[BrowserController] = None
        
        # State tracking
        self.is_running = False
        self.last_gesture_time = 0
        self.gesture_cooldown = 0.1  # Minimal cooldown for maximum responsiveness
        self.current_gesture = GestureType.NONE
        
        # Setup logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Get project root directory
        self.project_root = Path(__file__).parent.parent
        self.demo_path = self.project_root / "demo"
        
    def _setup_logging(self):
        """Setup logging configuration."""
        log_level = logging.DEBUG if self.debug else logging.INFO
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('aircanvas.log')
            ]
        )
    
    def initialize(self) -> bool:
        """
        Initialize all components.
        
        Returns:
            True if initialization successful, False otherwise.
        """
        try:
            self.logger.info("Initializing AirCanvas...")
            
            # Initialize hand detector with optimized parameters
            self.hand_detector = HandDetector(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.6,  # Reduced for more sensitive detection
                min_tracking_confidence=0.4   # Reduced for more sensitive tracking
            )
            self.logger.info("Hand detector initialized")
            
            # Initialize gesture recognizer with optimized parameters for better sensitivity
            self.gesture_recognizer = GestureRecognizer(
                swipe_threshold=0.03,  # Further reduced threshold for more sensitive swipe detection
                click_threshold=0.02,  # Further reduced threshold for more sensitive click detection
                gesture_hold_time=0.05  # Minimal hold time for immediate recognition
            )
            self.logger.info("Gesture recognizer initialized")
            
            # Initialize browser controller
            self.browser_controller = BrowserController(
                headless=self.headless,
                window_size=(1920, 1080),
                implicit_wait=10
            )
            
            if not self.browser_controller.initialize():
                self.logger.error("Failed to initialize browser controller")
                return False
            self.logger.info("Browser controller initialized")
            
            # Setup custom gesture mappings
            self._setup_gesture_mappings()
            
            self.logger.info("AirCanvas initialization completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize AirCanvas: {e}")
            return False
    
    def _setup_gesture_mappings(self):
        """Setup custom gesture to action mappings."""
        if not self.browser_controller:
            return
        
        # Get the gesture mapper
        gesture_mapper = self.browser_controller.gesture_mapper
        
        # Core gesture mappings only
        custom_mappings = {
            'swipe_left': 'next_page',      # 左滑：下一页
            'swipe_right': 'prev_page',     # 右滑：上一页
            'swipe_up': 'scroll_up',        # 上滑：向上滚动
            'swipe_down': 'scroll_down'     # 下滑：向下滚动
        }
        
        # Apply custom mappings
        for gesture, action in custom_mappings.items():
            gesture_mapper.set_gesture_mapping(gesture, action)
        
        self.logger.info("Custom gesture mappings configured")
    
    def run(self):
        """Run the main application loop."""
        if not self.initialize():
            self.logger.error("Failed to initialize AirCanvas")
            return
        
        # Open demo page
        demo_url = f"file://{self.demo_path / 'dashboard.html'}"
        if not self.browser_controller.navigate_to(demo_url):
            self.logger.error("Failed to open demo page")
            return
        
        # Initialize camera
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            self.logger.error(f"Failed to open camera {self.camera_index}")
            return
        
        # Set camera properties for better performance and responsiveness
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 60)  # Increased FPS for better responsiveness
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer size for lower latency
        cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)  # Disable autofocus for more consistent performance
        
        self.logger.info("Starting AirCanvas main loop...")
        self.is_running = True
        
        try:
            while self.is_running:
                # Read frame from camera
                ret, frame = cap.read()
                if not ret:
                    self.logger.warning("Failed to read frame from camera")
                    continue
                
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Detect hands and recognize gestures
                annotated_frame, hand_landmarks_list = self.hand_detector.detect_hands(frame)
                
                # Add frame info
                h, w = frame.shape[:2]
                cv2.putText(annotated_frame, f"Frame: {w}x{h}", (10, h - 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                
                if hand_landmarks_list:
                    # Process the first detected hand
                    landmarks = hand_landmarks_list[0]
                    
                    # Recognize gesture
                    current_time = time.time()
                    gesture = self.gesture_recognizer.recognize_gesture(landmarks, current_time)
                    
                    # Process gesture if it's new and cooldown has passed
                    if (gesture != self.current_gesture and 
                        gesture != GestureType.NONE and
                        current_time - self.last_gesture_time > self.gesture_cooldown):
                        
                        self._process_gesture(gesture)
                        self.current_gesture = gesture
                        self.last_gesture_time = current_time
                        
                        # Reset gesture state for continuous detection
                        if self.gesture_recognizer:
                            self.gesture_recognizer.reset()
                    
                    # Also process gesture if it's a swipe and we haven't processed it recently
                    elif (gesture in [GestureType.SWIPE_LEFT, GestureType.SWIPE_RIGHT, 
                                     GestureType.SWIPE_UP, GestureType.SWIPE_DOWN] and
                          current_time - self.last_gesture_time > self.gesture_cooldown):
                        
                        self._process_gesture(gesture)
                        self.current_gesture = gesture
                        self.last_gesture_time = current_time
                    
                    # Draw gesture information on frame
                    self._draw_gesture_info(annotated_frame, gesture, landmarks)
                    
                    # Add hand detection status
                    cv2.putText(annotated_frame, f"Hands detected: {len(hand_landmarks_list)}", 
                               (10, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
                else:
                    # No hand detected
                    self.current_gesture = GestureType.NONE
                    cv2.putText(annotated_frame, "No hand detected - Show your hand to camera", 
                               (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                    cv2.putText(annotated_frame, "Hands detected: 0", 
                               (10, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)
                
                # Display frame
                cv2.imshow('AirCanvas - Gesture Control', annotated_frame)
                
                # Check for exit conditions
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == 27:  # 'q' or ESC
                    break
                elif key == ord('r'):  # Reset
                    self._reset_gesture_state()
                
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}")
        finally:
            self._cleanup(cap)
    
    def _process_gesture(self, gesture: GestureType):
        """
        Process a recognized gesture.
        
        Args:
            gesture: Recognized gesture type.
        """
        self.logger.info(f"Processing gesture: {gesture.value}")
        
        if not self.browser_controller:
            return
        
        # Execute browser action based on gesture
        success = self.browser_controller.execute_gesture_action(gesture.value)
        
        if success:
            self.logger.info(f"Successfully executed action for gesture: {gesture.value}")
        else:
            self.logger.warning(f"Failed to execute action for gesture: {gesture.value}")
    
    def _draw_gesture_info(self, frame, gesture: GestureType, landmarks):
        """
        Draw gesture information on the frame.
        
        Args:
            frame: OpenCV frame to draw on.
            gesture: Current gesture.
            landmarks: Hand landmarks.
        """
        # Draw gesture type
        gesture_text = f"Gesture: {gesture.value}"
        cv2.putText(frame, gesture_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Draw hand center
        if landmarks is not None and len(landmarks) > 0:
            hand_center = self.hand_detector.get_hand_center(landmarks)
            h, w = frame.shape[:2]
            center_x = int(hand_center[0] * w)
            center_y = int(hand_center[1] * h)
            
            cv2.circle(frame, (center_x, center_y), 10, (255, 0, 0), -1)
            cv2.putText(frame, "Hand Center", (center_x + 15, center_y - 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        
        # Draw instructions
        instructions = [
            "Controls:",
            "Q/ESC - Quit",
            "R - Reset",
            "P - Pause/Resume"
        ]
        
        y_offset = frame.shape[0] - 100
        for i, instruction in enumerate(instructions):
            cv2.putText(frame, instruction, (10, y_offset + i * 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    def _reset_gesture_state(self):
        """Reset gesture recognition state."""
        if self.gesture_recognizer:
            self.gesture_recognizer.reset()
        self.current_gesture = GestureType.NONE
        self.logger.info("Gesture state reset")
    
    
    def _cleanup(self, cap):
        """Cleanup resources."""
        self.logger.info("Cleaning up resources...")
        
        # Release camera
        if cap:
            cap.release()
        
        # Close OpenCV windows
        cv2.destroyAllWindows()
        
        # Close browser
        if self.browser_controller:
            self.browser_controller.close()
        
        # Release hand detector
        if self.hand_detector:
            self.hand_detector.release()
        
        self.logger.info("Cleanup completed")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='AirCanvas - Gesture-controlled browser interaction')
    parser.add_argument('--camera', type=int, default=0, help='Camera device index (default: 0)')
    parser.add_argument('--headless', action='store_true', help='Run browser in headless mode')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    # Create and run AirCanvas
    app = AirCanvas(
        camera_index=args.camera,
        headless=args.headless,
        debug=args.debug
    )
    
    try:
        app.run()
    except Exception as e:
        logging.error(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
