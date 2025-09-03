"""
Base page object implementation.
Following Dependency Inversion Principle (DIP) - depends on abstractions, not concretions.
Uses Template Method pattern for common page operations.
"""

import time
from typing import List, Optional, Tuple, Any
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.support.ui import Select

from src.core.interfaces import IPageObject, IElementLocator, IElementInteractor
from src.core.config_manager import config_manager
from src.core.logger import logger


class BasePage(IPageObject, IElementLocator, IElementInteractor):
    """Base page object with common functionality for all pages."""
    
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(
            driver, 
            config_manager.get_config('timeouts.explicit_wait', 10)
        )
        self.actions = ActionChains(driver)
        self._page_load_timeout = config_manager.get_config('timeouts.page_load', 30)
    
    # IElementLocator implementation
    def find_element(self, locator: Tuple[str, str]) -> WebElement:
        """Find a single element."""
        try:
            element = self.driver.find_element(*locator)
            logger.debug(f"Found element: {locator}")
            return element
        except NoSuchElementException as e:
            logger.error(f"Element not found: {locator}")
            raise e
    
    def find_elements(self, locator: Tuple[str, str]) -> List[WebElement]:
        """Find multiple elements."""
        try:
            elements = self.driver.find_elements(*locator)
            logger.debug(f"Found {len(elements)} elements: {locator}")
            return elements
        except Exception as e:
            logger.error(f"Error finding elements: {locator} - {str(e)}")
            raise e
    
    def wait_for_element(self, locator: Tuple[str, str], timeout: int = None) -> WebElement:
        """Wait for element to be present and return it."""
        timeout = timeout or config_manager.get_config('timeouts.element_wait', 5)
        try:
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.presence_of_element_located(locator))
            logger.debug(f"Element found after wait: {locator}")
            return element
        except TimeoutException as e:
            logger.error(f"Element not found within {timeout}s: {locator}")
            raise e
    
    def wait_for_element_clickable(self, locator: Tuple[str, str], timeout: int = None) -> WebElement:
        """Wait for element to be clickable and return it."""
        timeout = timeout or config_manager.get_config('timeouts.element_wait', 5)
        try:
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.element_to_be_clickable(locator))
            logger.debug(f"Element clickable after wait: {locator}")
            return element
        except TimeoutException as e:
            logger.error(f"Element not clickable within {timeout}s: {locator}")
            raise e
    
    def wait_for_element_visible(self, locator: Tuple[str, str], timeout: int = None) -> WebElement:
        """Wait for element to be visible and return it."""
        timeout = timeout or config_manager.get_config('timeouts.element_wait', 5)
        try:
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.visibility_of_element_located(locator))
            logger.debug(f"Element visible after wait: {locator}")
            return element
        except TimeoutException as e:
            logger.error(f"Element not visible within {timeout}s: {locator}")
            raise e
    
    # IElementInteractor implementation
    def click(self, locator: Tuple[str, str]) -> None:
        """Click on an element."""
        try:
            element = self.wait_for_element_clickable(locator)
            element.click()
            logger.debug(f"Clicked element: {locator}")
        except Exception as e:
            logger.error(f"Failed to click element: {locator} - {str(e)}")
            raise e
    
    def send_keys(self, locator: Tuple[str, str], text: str) -> None:
        """Send text to an element."""
        try:
            element = self.wait_for_element_visible(locator)
            element.clear()
            element.send_keys(text)
            logger.debug(f"Sent keys to element: {locator}")
        except Exception as e:
            logger.error(f"Failed to send keys to element: {locator} - {str(e)}")
            raise e
    
    def get_text(self, locator: Tuple[str, str]) -> str:
        """Get text from an element."""
        try:
            element = self.wait_for_element_visible(locator)
            text = element.text
            logger.debug(f"Got text from element: {locator} - '{text}'")
            return text
        except Exception as e:
            logger.error(f"Failed to get text from element: {locator} - {str(e)}")
            raise e
    
    def is_displayed(self, locator: Tuple[str, str]) -> bool:
        """Check if element is displayed."""
        try:
            element = self.find_element(locator)
            is_displayed = element.is_displayed()
            logger.debug(f"Element display status: {locator} - {is_displayed}")
            return is_displayed
        except NoSuchElementException:
            logger.debug(f"Element not found: {locator}")
            return False
        except Exception as e:
            logger.error(f"Error checking element display: {locator} - {str(e)}")
            return False
    
    # Additional utility methods
    def get_attribute(self, locator: Tuple[str, str], attribute: str) -> str:
        """Get attribute value from an element."""
        try:
            element = self.wait_for_element(locator)
            value = element.get_attribute(attribute)
            logger.debug(f"Got attribute '{attribute}' from element: {locator} - '{value}'")
            return value
        except Exception as e:
            logger.error(f"Failed to get attribute from element: {locator} - {str(e)}")
            raise e
    
    def select_dropdown_by_text(self, locator: Tuple[str, str], text: str) -> None:
        """Select dropdown option by visible text."""
        try:
            element = self.wait_for_element_clickable(locator)
            select = Select(element)
            select.select_by_visible_text(text)
            logger.debug(f"Selected dropdown option by text: {locator} - '{text}'")
        except Exception as e:
            logger.error(f"Failed to select dropdown option: {locator} - {str(e)}")
            raise e
    
    def select_dropdown_by_value(self, locator: Tuple[str, str], value: str) -> None:
        """Select dropdown option by value."""
        try:
            element = self.wait_for_element_clickable(locator)
            select = Select(element)
            select.select_by_value(value)
            logger.debug(f"Selected dropdown option by value: {locator} - '{value}'")
        except Exception as e:
            logger.error(f"Failed to select dropdown option: {locator} - {str(e)}")
            raise e
    
    def hover_over_element(self, locator: Tuple[str, str]) -> None:
        """Hover over an element."""
        try:
            element = self.wait_for_element_visible(locator)
            self.actions.move_to_element(element).perform()
            logger.debug(f"Hovered over element: {locator}")
        except Exception as e:
            logger.error(f"Failed to hover over element: {locator} - {str(e)}")
            raise e
    
    def double_click(self, locator: Tuple[str, str]) -> None:
        """Double click on an element."""
        try:
            element = self.wait_for_element_clickable(locator)
            self.actions.double_click(element).perform()
            logger.debug(f"Double clicked element: {locator}")
        except Exception as e:
            logger.error(f"Failed to double click element: {locator} - {str(e)}")
            raise e
    
    def right_click(self, locator: Tuple[str, str]) -> None:
        """Right click on an element."""
        try:
            element = self.wait_for_element_clickable(locator)
            self.actions.context_click(element).perform()
            logger.debug(f"Right clicked element: {locator}")
        except Exception as e:
            logger.error(f"Failed to right click element: {locator} - {str(e)}")
            raise e
    
    def scroll_to_element(self, locator: Tuple[str, str]) -> None:
        """Scroll to an element."""
        try:
            element = self.wait_for_element(locator)
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            logger.debug(f"Scrolled to element: {locator}")
        except Exception as e:
            logger.error(f"Failed to scroll to element: {locator} - {str(e)}")
            raise e
    
    def press_key(self, key: str) -> None:
        """Press a key."""
        try:
            self.actions.send_keys(getattr(Keys, key.upper())).perform()
            logger.debug(f"Pressed key: {key}")
        except Exception as e:
            logger.error(f"Failed to press key: {key} - {str(e)}")
            raise e
    
    def switch_to_frame(self, frame_locator: Tuple[str, str]) -> None:
        """Switch to iframe."""
        try:
            frame = self.wait_for_element(frame_locator)
            self.driver.switch_to.frame(frame)
            logger.debug(f"Switched to frame: {frame_locator}")
        except Exception as e:
            logger.error(f"Failed to switch to frame: {frame_locator} - {str(e)}")
            raise e
    
    def switch_to_default_content(self) -> None:
        """Switch back to default content."""
        try:
            self.driver.switch_to.default_content()
            logger.debug("Switched to default content")
        except Exception as e:
            logger.error(f"Failed to switch to default content: {str(e)}")
            raise e
    
    def wait_for_text_in_element(self, locator: Tuple[str, str], text: str, timeout: int = None) -> bool:
        """Wait for specific text to appear in element."""
        timeout = timeout or config_manager.get_config('timeouts.element_wait', 5)
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.text_to_be_present_in_element(locator, text))
            logger.debug(f"Text '{text}' found in element: {locator}")
            return True
        except TimeoutException:
            logger.error(f"Text '{text}' not found in element within {timeout}s: {locator}")
            return False
    
    def wait_for_page_title(self, title: str, timeout: int = None) -> bool:
        """Wait for page title to match."""
        timeout = timeout or self._page_load_timeout
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.title_contains(title))
            logger.debug(f"Page title contains: '{title}'")
            return True
        except TimeoutException:
            logger.error(f"Page title doesn't contain '{title}' within {timeout}s")
            return False
    
    def get_page_title(self) -> str:
        """Get current page title."""
        title = self.driver.title
        logger.debug(f"Current page title: '{title}'")
        return title
    
    def get_current_url(self) -> str:
        """Get current URL."""
        url = self.driver.current_url
        logger.debug(f"Current URL: '{url}'")
        return url
    
    def refresh_page(self) -> None:
        """Refresh the current page."""
        try:
            self.driver.refresh()
            logger.debug("Page refreshed")
        except Exception as e:
            logger.error(f"Failed to refresh page: {str(e)}")
            raise e
    
    def navigate_back(self) -> None:
        """Navigate back in browser history."""
        try:
            self.driver.back()
            logger.debug("Navigated back")
        except Exception as e:
            logger.error(f"Failed to navigate back: {str(e)}")
            raise e
    
    def navigate_forward(self) -> None:
        """Navigate forward in browser history."""
        try:
            self.driver.forward()
            logger.debug("Navigated forward")
        except Exception as e:
            logger.error(f"Failed to navigate forward: {str(e)}")
            raise e
    
    # Abstract methods to be implemented by specific page objects
    def is_page_loaded(self) -> bool:
        """Verify if the page is loaded correctly."""
        # Default implementation - can be overridden
        try:
            # Wait for document to be ready
            wait = WebDriverWait(self.driver, self._page_load_timeout)
            wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")
            logger.debug("Page loaded successfully")
            return True
        except TimeoutException:
            logger.error("Page failed to load within timeout")
            return False
    
    def wait_for_page_load(self) -> None:
        """Wait for page to load completely."""
        if not self.is_page_loaded():
            raise TimeoutException("Page failed to load within the specified timeout")
