"""
Browser action definitions for gesture-controlled interactions.
"""

from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass


class ActionType(Enum):
    """Enumeration of supported browser actions."""
    CLICK = "click"
    DOUBLE_CLICK = "double_click"
    SCROLL_UP = "scroll_up"
    SCROLL_DOWN = "scroll_down"
    SCROLL_LEFT = "scroll_left"
    SCROLL_RIGHT = "scroll_right"
    NAVIGATE_BACK = "navigate_back"
    NAVIGATE_FORWARD = "navigate_forward"
    REFRESH = "refresh"
    ZOOM_IN = "zoom_in"
    ZOOM_OUT = "zoom_out"
    SWITCH_TAB = "switch_tab"
    CLOSE_TAB = "close_tab"
    NEW_TAB = "new_tab"
    PAUSE = "pause"
    RESUME = "resume"


@dataclass
class ActionConfig:
    """Configuration for browser actions."""
    action_type: ActionType
    target: Optional[str] = None  # CSS selector, URL, or other target
    parameters: Optional[Dict[str, Any]] = None
    delay: float = 0.1  # Delay before executing action
    repeat_count: int = 1  # Number of times to repeat action


class ActionRegistry:
    """Registry for managing browser actions."""
    
    def __init__(self):
        """Initialize the action registry."""
        self.actions: Dict[str, ActionConfig] = {}
        self._setup_default_actions()
    
    def _setup_default_actions(self):
        """Setup default action configurations."""
        default_actions = {
            # Navigation actions
            "navigate_home": ActionConfig(
                action_type=ActionType.CLICK,
                target="a[href='dashboard.html']",
                delay=0.2
            ),
            "navigate_dashboard": ActionConfig(
                action_type=ActionType.CLICK,
                target="a[href='dashboard.html']",
                delay=0.2
            ),
            "navigate_analytics": ActionConfig(
                action_type=ActionType.CLICK,
                target="a[href='page1.html']",
                delay=0.2
            ),
            
            # Page navigation
            "next_page": ActionConfig(
                action_type=ActionType.CLICK,
                target=".next-page, .page-next, [data-action='next']",
                delay=0.3
            ),
            "prev_page": ActionConfig(
                action_type=ActionType.CLICK,
                target=".prev-page, .page-prev, [data-action='prev']",
                delay=0.3
            ),
            
            # Scrolling actions
            "scroll_up": ActionConfig(
                action_type=ActionType.SCROLL_UP,
                parameters={"amount": 300},
                delay=0.1
            ),
            "scroll_down": ActionConfig(
                action_type=ActionType.SCROLL_DOWN,
                parameters={"amount": 300},
                delay=0.1
            ),
            "scroll_left": ActionConfig(
                action_type=ActionType.SCROLL_LEFT,
                parameters={"amount": 300},
                delay=0.1
            ),
            "scroll_right": ActionConfig(
                action_type=ActionType.SCROLL_RIGHT,
                parameters={"amount": 300},
                delay=0.1
            ),
            
            # Interactive elements
            "toggle_menu": ActionConfig(
                action_type=ActionType.CLICK,
                target=".control-btn[data-action='toggle-menu'], .menu-toggle, .hamburger, [data-toggle='menu']",
                delay=0.2
            ),
            "close_modal": ActionConfig(
                action_type=ActionType.CLICK,
                target=".modal-close, .close-btn, [data-dismiss='modal']",
                delay=0.2
            ),
            "toggle_sidebar": ActionConfig(
                action_type=ActionType.CLICK,
                target=".sidebar-toggle, [data-toggle='sidebar']",
                delay=0.2
            ),
            
            # Chart interactions
            "zoom_chart": ActionConfig(
                action_type=ActionType.ZOOM_IN,
                target=".chart-container",
                delay=0.3
            ),
            "reset_chart": ActionConfig(
                action_type=ActionType.CLICK,
                target=".chart-reset, [data-action='reset-chart']",
                delay=0.2
            ),
            
            # Tab management
            "switch_to_tab_1": ActionConfig(
                action_type=ActionType.SWITCH_TAB,
                parameters={"tab_index": 0},
                delay=0.2
            ),
            "switch_to_tab_2": ActionConfig(
                action_type=ActionType.SWITCH_TAB,
                parameters={"tab_index": 1},
                delay=0.2
            ),
            "switch_to_tab_3": ActionConfig(
                action_type=ActionType.SWITCH_TAB,
                parameters={"tab_index": 2},
                delay=0.2
            ),
            
            # Control actions
            "pause_gestures": ActionConfig(
                action_type=ActionType.PAUSE,
                delay=0.1
            ),
            "resume_gestures": ActionConfig(
                action_type=ActionType.RESUME,
                delay=0.1
            )
        }
        
        self.actions.update(default_actions)
    
    def register_action(self, name: str, config: ActionConfig):
        """
        Register a new action.
        
        Args:
            name: Action name.
            config: Action configuration.
        """
        self.actions[name] = config
    
    def get_action(self, name: str) -> Optional[ActionConfig]:
        """
        Get action configuration by name.
        
        Args:
            name: Action name.
            
        Returns:
            Action configuration or None if not found.
        """
        return self.actions.get(name)
    
    def list_actions(self) -> Dict[str, ActionConfig]:
        """
        List all registered actions.
        
        Returns:
            Dictionary of all registered actions.
        """
        return self.actions.copy()
    
    def remove_action(self, name: str) -> bool:
        """
        Remove an action from registry.
        
        Args:
            name: Action name to remove.
            
        Returns:
            True if action was removed, False if not found.
        """
        if name in self.actions:
            del self.actions[name]
            return True
        return False


class GestureActionMapper:
    """Maps gestures to browser actions."""
    
    def __init__(self, action_registry: ActionRegistry):
        """
        Initialize the gesture action mapper.
        
        Args:
            action_registry: Action registry instance.
        """
        self.action_registry = action_registry
        self.gesture_mappings = {}
        self._setup_default_mappings()
    
    def _setup_default_mappings(self):
        """Setup default gesture to action mappings."""
        default_mappings = {
            # Pointing gestures
            "point": "navigate_dashboard",
            "click": "toggle_menu",
            "two_finger_point": "zoom_chart",
            
            # Swipe gestures
            "swipe_left": "next_page",
            "swipe_right": "prev_page",
            "swipe_up": "scroll_up",
            "swipe_down": "scroll_down",
            
            # Hand gestures
            "fist": "pause_gestures",
            "open_palm": "resume_gestures",
            "thumbs_up": "navigate_home",
            "thumbs_down": "close_modal"
        }
        
        self.gesture_mappings.update(default_mappings)
    
    def map_gesture_to_action(self, gesture: str) -> Optional[ActionConfig]:
        """
        Map a gesture to a browser action.
        
        Args:
            gesture: Gesture name.
            
        Returns:
            Action configuration or None if no mapping found.
        """
        action_name = self.gesture_mappings.get(gesture)
        if action_name:
            return self.action_registry.get_action(action_name)
        return None
    
    def set_gesture_mapping(self, gesture: str, action_name: str):
        """
        Set a custom gesture to action mapping.
        
        Args:
            gesture: Gesture name.
            action_name: Action name to map to.
        """
        self.gesture_mappings[gesture] = action_name
    
    def remove_gesture_mapping(self, gesture: str) -> bool:
        """
        Remove a gesture mapping.
        
        Args:
            gesture: Gesture name to remove mapping for.
            
        Returns:
            True if mapping was removed, False if not found.
        """
        if gesture in self.gesture_mappings:
            del self.gesture_mappings[gesture]
            return True
        return False
    
    def get_all_mappings(self) -> Dict[str, str]:
        """
        Get all gesture mappings.
        
        Returns:
            Dictionary of gesture to action name mappings.
        """
        return self.gesture_mappings.copy()
    
    def get_available_gestures(self) -> list:
        """
        Get list of available gestures.
        
        Returns:
            List of gesture names.
        """
        return list(self.gesture_mappings.keys())
    
    def get_available_actions(self) -> list:
        """
        Get list of available actions.
        
        Returns:
            List of action names.
        """
        return list(self.action_registry.actions.keys())
