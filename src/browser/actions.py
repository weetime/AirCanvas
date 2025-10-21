"""
Browser action definitions for gesture-controlled interactions.
"""

from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass


class ActionType(Enum):
    """Enumeration of supported browser actions - core functionality only."""
    CLICK = "click"
    SCROLL_UP = "scroll_up"
    SCROLL_DOWN = "scroll_down"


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
        """Setup default action configurations - only core gestures."""
        default_actions = {
            # Core page navigation - balanced delays for stable responsiveness
            "next_page": ActionConfig(
                action_type=ActionType.CLICK,
                target=".next-page, [data-action='next']",
                delay=0.1  # Balanced delay
            ),
            "prev_page": ActionConfig(
                action_type=ActionType.CLICK,
                target=".prev-page, [data-action='prev']",
                delay=0.1  # Balanced delay
            ),
            
            # Core scrolling actions - balanced delays for stable responsiveness
            "scroll_up": ActionConfig(
                action_type=ActionType.SCROLL_UP,
                parameters={"amount": 500},
                delay=0.05  # Balanced delay
            ),
            "scroll_down": ActionConfig(
                action_type=ActionType.SCROLL_DOWN,
                parameters={"amount": 500},
                delay=0.05  # Balanced delay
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
        """Setup default gesture to action mappings - only core gestures."""
        default_mappings = {
            # Core swipe gestures only
            "swipe_left": "next_page",      # 左滑：下一页
            "swipe_right": "prev_page",     # 右滑：上一页
            "swipe_up": "scroll_up",        # 上滑：向上滚动
            "swipe_down": "scroll_down"     # 下滑：向下滚动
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
