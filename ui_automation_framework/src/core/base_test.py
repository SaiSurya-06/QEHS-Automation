"""
Base test class providing common test functionality.
Following Template Method pattern and DRY principle.
Compatible with both pytest and unittest.
"""

import pytest
import os
from datetime import datetime
from typing import Dict, Any, Optional
from selenium.webdriver.remote.webdriver import WebDriver

from src.core.driver_factory import driver_factory
from src.core.config_manager import config_manager
from src.core.logger import logger
from src.utils.test_data_provider import test_data_provider


class BaseTest:
    """Base test class with common setup and teardown functionality for pytest."""
    
    def setup_method(self, method) -> None:
        """Set up test environment before each test method (pytest style)."""
        self.test_name = method.__name__
        logger.set_test_context(self.test_name)
        logger.log_test_start(self.test_name)
        
        # Initialize test data
        self.test_data = self._get_test_data()
        
        # Create WebDriver instance
        browser_type = config_manager.get_config('browser.default', 'chrome')
        self.driver = driver_factory.create_driver(browser_type)
        
        # Page objects will be initialized in individual test classes as needed
        # This provides flexibility for different applications
        
        # Test timing
        self.start_time = datetime.now()
        
        logger.info(f"Test setup completed for: {self.test_name}")
    
    def teardown_method(self, method) -> None:
        """Clean up test environment after each test method (pytest style)."""
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        # Take screenshot on failure if configured
        if self._test_failed() and config_manager.get_config('test_execution.screenshot_on_failure', True):
            self._take_screenshot_on_failure()
        
        # Close WebDriver
        if hasattr(self, 'driver') and self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                logger.error(f"Error closing driver: {str(e)}")
        
        # Log test completion
        test_status = "FAILED" if self._test_failed() else "PASSED"
        logger.log_test_end(self.test_name, test_status, duration)
        
        logger.info(f"Test teardown completed for: {self.test_name}")
    
    # Keep unittest compatibility
    def setUp(self) -> None:
        """Set up test environment before each test (unittest style)."""
        import inspect
        method = inspect.currentframe().f_back.f_code
        class MockMethod:
            __name__ = getattr(self, '_testMethodName', 'unknown_test')
        self.setup_method(MockMethod())
    
    def tearDown(self) -> None:
        """Clean up test environment after each test (unittest style)."""
        import inspect
        method = inspect.currentframe().f_back.f_code
        class MockMethod:
            __name__ = getattr(self, '_testMethodName', 'unknown_test')
        self.teardown_method(MockMethod())
    
    def _get_test_data(self) -> Dict[str, Any]:
        """Get test data for current test."""
        try:
            # Try to get test-specific data first
            test_data = test_data_provider.get_test_data(self.test_name, 'static')
            
            # If no specific data found, get common test data
            if not test_data:
                test_data = test_data_provider.get_test_data('login_valid', 'static')
            
            logger.debug(f"Retrieved test data for: {self.test_name}")
            return test_data
        except Exception as e:
            logger.warning(f"Failed to get test data for {self.test_name}: {str(e)}")
            return {}
    
    def _test_failed(self) -> bool:
        """Check if current test failed (pytest compatible)."""
        # For pytest, check if there's an exception in the current context
        if hasattr(self, '_pytest_current_test_failed'):
            return self._pytest_current_test_failed
        
        # For unittest compatibility
        if hasattr(self, '_outcome'):
            return len(self._outcome.failures) > 0 or len(self._outcome.errors) > 0
        
        # Default to False if we can't determine
        return False
    
    def _take_screenshot_on_failure(self) -> None:
        """Take screenshot when test fails."""
        try:
            screenshot_dir = "screenshots/failures"
            os.makedirs(screenshot_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_name = f"{self.test_name}_{timestamp}.png"
            screenshot_path = os.path.join(screenshot_dir, screenshot_name)
            
            self.driver.save_screenshot(screenshot_path)
            logger.info(f"Failure screenshot saved: {screenshot_path}")
        except Exception as e:
            logger.error(f"Failed to take screenshot on failure: {str(e)}")
    
    # Common test utilities (page-specific methods should be in individual test classes)
    def get_current_url(self) -> str:
        """Get current page URL."""
        return self.driver.current_url
    
    def get_page_title(self) -> str:
        """Get current page title.""" 
        return self.driver.title
    
    def assert_url_contains(self, expected_text: str, message: str = None):
        """Assert that current URL contains expected text."""
        current_url = self.get_current_url()
        if message is None:
            message = f"URL should contain '{expected_text}'"
        assert expected_text in current_url, f"{message}. Current URL: {current_url}"
    
    def assert_element_displayed(self, page_object, locator: tuple, message: str = "") -> None:
        """Custom assertion for element visibility (pytest compatible)."""
        is_displayed = page_object.is_displayed(locator)
        if not message:
            message = f"Element {locator} should be displayed"
        
        assert is_displayed, message
        logger.log_assertion(message, is_displayed)
    
    def assert_text_equals(self, page_object, locator: tuple, expected_text: str, message: str = "") -> None:
        """Custom assertion for text comparison (pytest compatible)."""
        actual_text = page_object.get_text(locator)
        if not message:
            message = f"Text should be '{expected_text}', but was '{actual_text}'"
        
        assert actual_text == expected_text, message
        logger.log_assertion(f"Text verification: expected='{expected_text}', actual='{actual_text}'", True)
    
    def assert_url_contains(self, expected_url_part: str, message: str = "") -> None:
        """Custom assertion for URL verification (pytest compatible)."""
        current_url = self.driver.current_url
        if not message:
            message = f"URL should contain '{expected_url_part}', but was '{current_url}'"
        
        assert expected_url_part in current_url, message
        logger.log_assertion(f"URL verification: expected to contain='{expected_url_part}', actual='{current_url}'", True)
    
    def take_screenshot(self, name: str) -> str:
        """Take a screenshot during test execution."""
        try:
            screenshot_dir = "screenshots/test_evidence"
            os.makedirs(screenshot_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_name = f"{name}_{timestamp}.png"
            screenshot_path = os.path.join(screenshot_dir, screenshot_name)
            
            self.driver.save_screenshot(screenshot_path)
            logger.info(f"Screenshot saved: {screenshot_path}")
            return screenshot_path
        except Exception as e:
            logger.error(f"Failed to take screenshot: {str(e)}")
            return ""
    
    def wait_and_assert_page_title(self, expected_title: str, timeout: int = 10) -> None:
        """Wait for and assert page title (pytest compatible)."""
        logger.log_step(f"Waiting for page title: {expected_title}")
        
        title_found = self.login_page.wait_for_page_title(expected_title, timeout)
        assert title_found, f"Page title should contain '{expected_title}' within {timeout} seconds"
        
        logger.log_assertion(f"Page title contains: {expected_title}", title_found)
    
    @classmethod
    def setUpClass(cls) -> None:
        """Set up test class - runs once before all tests in the class."""
        logger.info(f"Setting up test class: {cls.__name__}")
    
    @classmethod
    def tearDownClass(cls) -> None:
        """Tear down test class - runs once after all tests in the class."""
        logger.info(f"Tearing down test class: {cls.__name__}")
        # Clean up any remaining drivers
        driver_factory.quit_all_drivers()
