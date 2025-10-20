"""
Browser control module for AirCanvas.
"""

from .controller import BrowserController
from .actions import ActionType, ActionConfig, ActionRegistry, GestureActionMapper

__all__ = ['BrowserController', 'ActionType', 'ActionConfig', 'ActionRegistry', 'GestureActionMapper']
