"""
Browser controller for executing gesture-based actions.
"""

import time
import logging
from typing import Optional, Dict, Any, List
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from .actions import ActionType, ActionConfig, ActionRegistry, GestureActionMapper


class BrowserController:
    """Controls browser actions based on gesture inputs."""
    
    def __init__(self, 
                 headless: bool = False,
                 window_size: tuple = (1920, 1080),
                 implicit_wait: int = 10):
        """
        Initialize the browser controller.
        
        Args:
            headless: Whether to run browser in headless mode.
            window_size: Browser window size (width, height).
            implicit_wait: Implicit wait time for elements.
        """
        self.headless = headless
        self.window_size = window_size
        self.implicit_wait = implicit_wait
        
        self.driver: Optional[webdriver.Chrome] = None
        self.action_chains: Optional[ActionChains] = None
        self.wait: Optional[WebDriverWait] = None
        
        # Action management
        self.action_registry = ActionRegistry()
        self.gesture_mapper = GestureActionMapper(self.action_registry)
        
        # State tracking
        self.is_paused = False
        self.current_url = None
        self.action_history = []
        self.max_history_length = 50
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
    def initialize(self) -> bool:
        """
        Initialize the browser driver.
        
        Returns:
            True if initialization successful, False otherwise.
        """
        try:
            # Setup Chrome options
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument("--headless")
            
            chrome_options.add_argument(f"--window-size={self.window_size[0]},{self.window_size[1]}")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--remote-debugging-port=9222")
            
            # Initialize driver with better error handling
            try:
                # Try to use system ChromeDriver first
                self.driver = webdriver.Chrome(options=chrome_options)
            except Exception as e1:
                self.logger.warning(f"System ChromeDriver failed: {e1}")
                try:
                    # Fallback to WebDriverManager
                    service = Service(ChromeDriverManager().install())
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                except Exception as e2:
                    self.logger.error(f"WebDriverManager failed: {e2}")
                    raise Exception(f"Failed to initialize ChromeDriver: {e2}")
            self.driver.implicitly_wait(self.implicit_wait)
            
            # Initialize action chains and wait
            self.action_chains = ActionChains(self.driver)
            self.wait = WebDriverWait(self.driver, self.implicit_wait)
            
            self.logger.info("Browser controller initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize browser controller: {e}")
            return False
    
    def navigate_to(self, url: str) -> bool:
        """
        Navigate to a specific URL.
        
        Args:
            url: URL to navigate to.
            
        Returns:
            True if navigation successful, False otherwise.
        """
        if not self.driver:
            self.logger.error("Browser driver not initialized")
            return False
        
        try:
            self.driver.get(url)
            self.current_url = url
            self.logger.info(f"Navigated to: {url}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to navigate to {url}: {e}")
            return False
    
    def execute_gesture_action(self, gesture: str) -> bool:
        """
        Execute browser action based on gesture.
        
        Args:
            gesture: Gesture name.
            
        Returns:
            True if action executed successfully, False otherwise.
        """
        if self.is_paused:
            self.logger.info("Gesture actions are paused")
            return False
        
        # Map gesture to action
        action_config = self.gesture_mapper.map_gesture_to_action(gesture)
        if not action_config:
            self.logger.warning(f"No action mapping found for gesture: {gesture}")
            return False
        
        # Execute the action
        return self.execute_action(action_config)
    
    def execute_action(self, action_config: ActionConfig) -> bool:
        """
        Execute a specific browser action.
        
        Args:
            action_config: Action configuration.
            
        Returns:
            True if action executed successfully, False otherwise.
        """
        if not self.driver:
            self.logger.error("Browser driver not initialized")
            return False
        
        try:
            # Add delay if specified
            if action_config.delay > 0:
                time.sleep(action_config.delay)
            
            # Execute action based on type
            success = False
            for _ in range(action_config.repeat_count):
                if action_config.action_type == ActionType.CLICK:
                    success = self._execute_click(action_config)
                elif action_config.action_type == ActionType.DOUBLE_CLICK:
                    success = self._execute_double_click(action_config)
                elif action_config.action_type == ActionType.SCROLL_UP:
                    success = self._execute_scroll_up(action_config)
                elif action_config.action_type == ActionType.SCROLL_DOWN:
                    success = self._execute_scroll_down(action_config)
                elif action_config.action_type == ActionType.SCROLL_LEFT:
                    success = self._execute_scroll_left(action_config)
                elif action_config.action_type == ActionType.SCROLL_RIGHT:
                    success = self._execute_scroll_right(action_config)
                elif action_config.action_type == ActionType.NAVIGATE_BACK:
                    success = self._execute_navigate_back()
                elif action_config.action_type == ActionType.NAVIGATE_FORWARD:
                    success = self._execute_navigate_forward()
                elif action_config.action_type == ActionType.REFRESH:
                    success = self._execute_refresh()
                elif action_config.action_type == ActionType.ZOOM_IN:
                    success = self._execute_zoom_in(action_config)
                elif action_config.action_type == ActionType.ZOOM_OUT:
                    success = self._execute_zoom_out(action_config)
                elif action_config.action_type == ActionType.SWITCH_TAB:
                    success = self._execute_switch_tab(action_config)
                elif action_config.action_type == ActionType.CLOSE_TAB:
                    success = self._execute_close_tab()
                elif action_config.action_type == ActionType.NEW_TAB:
                    success = self._execute_new_tab()
                elif action_config.action_type == ActionType.PAUSE:
                    success = self._execute_pause()
                elif action_config.action_type == ActionType.RESUME:
                    success = self._execute_resume()
                else:
                    self.logger.warning(f"Unsupported action type: {action_config.action_type}")
                    return False
                
                if not success:
                    break
            
            # Record action in history
            if success:
                self._record_action(action_config)
                self.logger.info(f"Successfully executed action: {action_config.action_type}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to execute action {action_config.action_type}: {e}")
            return False
    
    def _execute_click(self, action_config: ActionConfig) -> bool:
        """Execute click action."""
        if action_config.target:
            try:
                element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, action_config.target)))
                element.click()
                return True
            except Exception as e:
                self.logger.error(f"Failed to click element {action_config.target}: {e}")
                return False
        else:
            # Click at current mouse position
            self.action_chains.click().perform()
            return True
    
    def _execute_double_click(self, action_config: ActionConfig) -> bool:
        """Execute double click action."""
        if action_config.target:
            try:
                element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, action_config.target)))
                self.action_chains.double_click(element).perform()
                return True
            except Exception as e:
                self.logger.error(f"Failed to double click element {action_config.target}: {e}")
                return False
        else:
            self.action_chains.double_click().perform()
            return True
    
    def _execute_scroll_up(self, action_config: ActionConfig) -> bool:
        """Execute scroll up action."""
        amount = action_config.parameters.get("amount", 300) if action_config.parameters else 300
        self.driver.execute_script(f"window.scrollBy(0, -{amount});")
        return True
    
    def _execute_scroll_down(self, action_config: ActionConfig) -> bool:
        """Execute scroll down action."""
        amount = action_config.parameters.get("amount", 300) if action_config.parameters else 300
        self.driver.execute_script(f"window.scrollBy(0, {amount});")
        return True
    
    def _execute_scroll_left(self, action_config: ActionConfig) -> bool:
        """Execute scroll left action."""
        amount = action_config.parameters.get("amount", 300) if action_config.parameters else 300
        self.driver.execute_script(f"window.scrollBy(-{amount}, 0);")
        return True
    
    def _execute_scroll_right(self, action_config: ActionConfig) -> bool:
        """Execute scroll right action."""
        amount = action_config.parameters.get("amount", 300) if action_config.parameters else 300
        self.driver.execute_script(f"window.scrollBy({amount}, 0);")
        return True
    
    def _execute_navigate_back(self) -> bool:
        """Execute navigate back action."""
        self.driver.back()
        return True
    
    def _execute_navigate_forward(self) -> bool:
        """Execute navigate forward action."""
        self.driver.forward()
        return True
    
    def _execute_refresh(self) -> bool:
        """Execute refresh action."""
        self.driver.refresh()
        return True
    
    def _execute_zoom_in(self, action_config: ActionConfig) -> bool:
        """Execute zoom in action."""
        if action_config.target:
            try:
                element = self.driver.find_element(By.CSS_SELECTOR, action_config.target)
                self.action_chains.move_to_element(element).perform()
            except Exception as e:
                self.logger.warning(f"Failed to find zoom target: {e}")
        self.driver.execute_script("document.body.style.zoom = (document.body.style.zoom || 1) * 1.2;")
        return True
    
    def _execute_zoom_out(self, action_config: ActionConfig) -> bool:
        """Execute zoom out action."""
        if action_config.target:
            try:
                element = self.driver.find_element(By.CSS_SELECTOR, action_config.target)
                self.action_chains.move_to_element(element).perform()
            except Exception as e:
                self.logger.warning(f"Failed to find zoom target: {e}")
        self.driver.execute_script("document.body.style.zoom = (document.body.style.zoom || 1) / 1.2;")
        return True
    
    def _execute_switch_tab(self, action_config: ActionConfig) -> bool:
        """Execute switch tab action."""
        tab_index = action_config.parameters.get("tab_index", 0) if action_config.parameters else 0
        try:
            handles = self.driver.window_handles
            if 0 <= tab_index < len(handles):
                self.driver.switch_to.window(handles[tab_index])
                return True
        except Exception as e:
            self.logger.error(f"Failed to switch to tab {tab_index}: {e}")
        return False
    
    def _execute_close_tab(self) -> bool:
        """Execute close tab action."""
        try:
            self.driver.close()
            # Switch to remaining tab if any
            handles = self.driver.window_handles
            if handles:
                self.driver.switch_to.window(handles[0])
            return True
        except Exception as e:
            self.logger.error(f"Failed to close tab: {e}")
            return False
    
    def _execute_new_tab(self) -> bool:
        """Execute new tab action."""
        try:
            self.driver.execute_script("window.open('');")
            handles = self.driver.window_handles
            self.driver.switch_to.window(handles[-1])
            return True
        except Exception as e:
            self.logger.error(f"Failed to create new tab: {e}")
            return False
    
    def _execute_pause(self) -> bool:
        """Execute pause action."""
        self.is_paused = True
        self.logger.info("Gesture actions paused")
        return True
    
    def _execute_resume(self) -> bool:
        """Execute resume action."""
        self.is_paused = False
        self.logger.info("Gesture actions resumed")
        return True
    
    def _record_action(self, action_config: ActionConfig):
        """Record action in history."""
        self.action_history.append({
            'action': action_config.action_type.value,
            'target': action_config.target,
            'timestamp': time.time()
        })
        
        # Keep history size manageable
        if len(self.action_history) > self.max_history_length:
            self.action_history.pop(0)
    
    def get_action_history(self) -> List[Dict[str, Any]]:
        """
        Get action execution history.
        
        Returns:
            List of action history records.
        """
        return self.action_history.copy()
    
    def clear_action_history(self):
        """Clear action execution history."""
        self.action_history.clear()
    
    def get_current_url(self) -> Optional[str]:
        """
        Get current browser URL.
        
        Returns:
            Current URL or None if not available.
        """
        if self.driver:
            try:
                return self.driver.current_url
            except Exception:
                return None
        return None
    
    def get_page_title(self) -> Optional[str]:
        """
        Get current page title.
        
        Returns:
            Page title or None if not available.
        """
        if self.driver:
            try:
                return self.driver.title
            except Exception:
                return None
        return None
    
    def take_screenshot(self, filename: str) -> bool:
        """
        Take a screenshot of current page.
        
        Args:
            filename: Screenshot filename.
            
        Returns:
            True if screenshot taken successfully, False otherwise.
        """
        if not self.driver:
            return False
        
        try:
            self.driver.save_screenshot(filename)
            return True
        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {e}")
            return False
    
    def close(self):
        """Close the browser and cleanup resources."""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info("Browser controller closed")
            except Exception as e:
                self.logger.error(f"Error closing browser: {e}")
            finally:
                self.driver = None
                self.action_chains = None
                self.wait = None
