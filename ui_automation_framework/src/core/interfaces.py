"""
Core interfaces for the UI automation framework.
Following Interface Segregation Principle (ISP) - segregating interfaces into smaller, specific ones.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement


class IWebDriverFactory(ABC):
    """Interface for WebDriver factory implementations."""
    
    @abstractmethod
    def create_driver(self, browser_type: str, **kwargs) -> WebDriver:
        """Create and return a WebDriver instance."""
        pass
    
    @abstractmethod
    def get_supported_browsers(self) -> List[str]:
        """Return list of supported browser types."""
        pass


class IElementLocator(ABC):
    """Interface for element location strategies."""
    
    @abstractmethod
    def find_element(self, locator: tuple) -> WebElement:
        """Find a single element."""
        pass
    
    @abstractmethod
    def find_elements(self, locator: tuple) -> List[WebElement]:
        """Find multiple elements."""
        pass
    
    @abstractmethod
    def wait_for_element(self, locator: tuple, timeout: int = 10) -> WebElement:
        """Wait for element to be present and return it."""
        pass


class IElementInteractor(ABC):
    """Interface for element interaction operations."""
    
    @abstractmethod
    def click(self, locator: tuple) -> None:
        """Click on an element."""
        pass
    
    @abstractmethod
    def send_keys(self, locator: tuple, text: str) -> None:
        """Send text to an element."""
        pass
    
    @abstractmethod
    def get_text(self, locator: tuple) -> str:
        """Get text from an element."""
        pass
    
    @abstractmethod
    def is_displayed(self, locator: tuple) -> bool:
        """Check if element is displayed."""
        pass


class ITestDataProvider(ABC):
    """Interface for test data providers."""
    
    @abstractmethod
    def get_test_data(self, test_name: str) -> Dict[str, Any]:
        """Get test data for a specific test."""
        pass


class IReportGenerator(ABC):
    """Interface for report generation."""
    
    @abstractmethod
    def generate_report(self, test_results: List[Dict[str, Any]]) -> str:
        """Generate and return report file path."""
        pass


class IConfigurationManager(ABC):
    """Interface for configuration management."""
    
    @abstractmethod
    def get_config(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        pass
    
    @abstractmethod
    def load_config(self, config_path: str) -> None:
        """Load configuration from file."""
        pass


class ILogger(ABC):
    """Interface for logging operations."""
    
    @abstractmethod
    def info(self, message: str) -> None:
        """Log info message."""
        pass
    
    @abstractmethod
    def error(self, message: str) -> None:
        """Log error message."""
        pass
    
    @abstractmethod
    def debug(self, message: str) -> None:
        """Log debug message."""
        pass


class ITestExecutor(ABC):
    """Interface for test execution strategies."""
    
    @abstractmethod
    def execute_tests(self, test_suite: List[str], parallel: bool = False) -> List[Dict[str, Any]]:
        """Execute test suite and return results."""
        pass


class IPageObject(ABC):
    """Base interface for all page objects."""
    
    @abstractmethod
    def is_page_loaded(self) -> bool:
        """Verify if the page is loaded correctly."""
        pass
