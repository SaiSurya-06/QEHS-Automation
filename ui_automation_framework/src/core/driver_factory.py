"""
WebDriver factory implementation.
Following Open/Closed Principle (OCP) - open for extension, closed for modification.
Uses Factory pattern for WebDriver creation.
"""

import os
import threading
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.remote.webdriver import WebDriver
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager

from src.core.interfaces import IWebDriverFactory
from src.core.config_manager import config_manager


class WebDriverFactory(IWebDriverFactory):
    """Factory for creating WebDriver instances with thread safety."""
    
    _thread_local = threading.local()
    _supported_browsers = ['chrome', 'firefox', 'edge']
    
    def __init__(self):
        self._driver_creators: Dict[str, callable] = {
            'chrome': self._create_chrome_driver,
            'firefox': self._create_firefox_driver,
            'edge': self._create_edge_driver
        }
    
    def create_driver(self, browser_type: str, **kwargs) -> WebDriver:
        """Create WebDriver instance based on browser type."""
        browser_type = browser_type.lower()
        
        if browser_type not in self._supported_browsers:
            raise ValueError(f"Unsupported browser: {browser_type}. Supported: {self._supported_browsers}")
        
        creator = self._driver_creators.get(browser_type)
        if not creator:
            raise NotImplementedError(f"Driver creator not implemented for: {browser_type}")
        
        driver = creator(**kwargs)
        self._configure_driver(driver)
        
        # Store driver in thread-local storage for thread safety
        if not hasattr(self._thread_local, 'drivers'):
            self._thread_local.drivers = []
        self._thread_local.drivers.append(driver)
        
        return driver
    
    def _create_chrome_driver(self, **kwargs) -> WebDriver:
        """Create Chrome WebDriver instance."""
        options = ChromeOptions()
        
        # Configure options from config and kwargs
        if config_manager.get_config('browser.headless', False) or kwargs.get('headless', False):
            options.add_argument('--headless')
        
        window_size = kwargs.get('window_size', config_manager.get_config('browser.window_size', '1920,1080'))
        options.add_argument(f'--window-size={window_size}')
        
        # Additional Chrome options for stability
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-logging')
        options.add_argument('--disable-web-security')
        options.add_argument('--allow-running-insecure-content')
        
        # Handle custom options
        custom_options = kwargs.get('options', [])
        for option in custom_options:
            options.add_argument(option)
        
        # Use WebDriver Manager for automatic driver management
        service = ChromeService(ChromeDriverManager().install())
        
        return webdriver.Chrome(service=service, options=options)
    
    def _create_firefox_driver(self, **kwargs) -> WebDriver:
        """Create Firefox WebDriver instance."""
        options = FirefoxOptions()
        
        if config_manager.get_config('browser.headless', False) or kwargs.get('headless', False):
            options.add_argument('--headless')
        
        window_size = kwargs.get('window_size', config_manager.get_config('browser.window_size', '1920,1080'))
        width, height = window_size.split(',')
        options.add_argument(f'--width={width}')
        options.add_argument(f'--height={height}')
        
        # Additional Firefox options
        options.add_argument('--disable-gpu')
        options.set_preference('dom.webnotifications.enabled', False)
        options.set_preference('media.volume_scale', '0.0')
        
        service = FirefoxService(GeckoDriverManager().install())
        
        return webdriver.Firefox(service=service, options=options)
    
    def _create_edge_driver(self, **kwargs) -> WebDriver:
        """Create Edge WebDriver instance."""
        options = EdgeOptions()
        
        if config_manager.get_config('browser.headless', False) or kwargs.get('headless', False):
            options.add_argument('--headless')
        
        window_size = kwargs.get('window_size', config_manager.get_config('browser.window_size', '1920,1080'))
        options.add_argument(f'--window-size={window_size}')
        
        # Additional Edge options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-extensions')
        
        service = EdgeService(EdgeChromiumDriverManager().install())
        
        return webdriver.Edge(service=service, options=options)
    
    def _configure_driver(self, driver: WebDriver) -> None:
        """Configure WebDriver with common settings."""
        # Set timeouts
        page_load_timeout = config_manager.get_config('browser.page_load_timeout', 30)
        implicit_wait = config_manager.get_config('browser.implicit_wait', 10)
        
        driver.set_page_load_timeout(page_load_timeout)
        driver.implicitly_wait(implicit_wait)
        
        # Maximize window if not headless
        if not config_manager.get_config('browser.headless', False):
            driver.maximize_window()
    
    def get_supported_browsers(self) -> List[str]:
        """Return list of supported browser types."""
        return self._supported_browsers.copy()
    
    def add_browser_support(self, browser_name: str, creator_function: callable) -> None:
        """Add support for a new browser type (Open/Closed Principle)."""
        browser_name = browser_name.lower()
        self._supported_browsers.append(browser_name)
        self._driver_creators[browser_name] = creator_function
    
    def get_current_driver(self) -> Optional[WebDriver]:
        """Get current thread's WebDriver instance."""
        if hasattr(self._thread_local, 'drivers') and self._thread_local.drivers:
            return self._thread_local.drivers[-1]
        return None
    
    def quit_all_drivers(self) -> None:
        """Quit all WebDriver instances for current thread."""
        if hasattr(self._thread_local, 'drivers'):
            for driver in self._thread_local.drivers:
                try:
                    driver.quit()
                except Exception:
                    pass  # Ignore errors during cleanup
            self._thread_local.drivers.clear()


# Singleton instance
driver_factory = WebDriverFactory()
