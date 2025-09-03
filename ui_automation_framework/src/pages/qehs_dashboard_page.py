"""
QEHS Calculators Dashboard Page Object

This module contains the page object for QEHS Calculators dashboard/home page
after successful login.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from src.core.base_page import BasePage
from src.core.logger import logger


class QEHSDashboardPage(BasePage):
    """
    Page Object for QEHS Calculators Dashboard Page
    
    This class represents the dashboard/home page after successful login
    and provides methods to interact with dashboard elements.
    """
    
    # Page locators
    USER_PROFILE = (By.CSS_SELECTOR, ".user-profile, .navbar .dropdown, .user-menu")
    LOGOUT_LINK = (By.LINK_TEXT, "Logout")
    LOGOUT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    DASHBOARD_TITLE = (By.CSS_SELECTOR, "h1, .page-title, .dashboard-title")
    CALCULATOR_CATEGORIES = (By.CSS_SELECTOR, ".calculator-category, .category-card")
    QUALITY_CALCULATORS = (By.LINK_TEXT, "Quality")
    ENVIRONMENT_CALCULATORS = (By.LINK_TEXT, "Environment") 
    HEALTH_CALCULATORS = (By.LINK_TEXT, "Health")
    SAFETY_CALCULATORS = (By.LINK_TEXT, "Safety")
    FIRE_CALCULATORS = (By.LINK_TEXT, "Fire")
    NAVIGATION_MENU = (By.CSS_SELECTOR, ".navbar, .nav-menu, .main-nav")
    WELCOME_MESSAGE = (By.CSS_SELECTOR, ".welcome, .greeting")


    def __init__(self, driver):
        """
        Initialize QEHS Dashboard Page
        
        Args:
            driver: WebDriver instance
        """
        super().__init__(driver)
        self.expected_url_part = "qehscalculators.pythonanywhere.com"
        self.logger = logger
        
    def is_page_loaded(self, timeout=10):
        """
        Check if the dashboard page is loaded
        
        Args:
            timeout: Maximum time to wait in seconds
            
        Returns:
            bool: True if dashboard page is loaded
        """
        try:
            # Wait for page to load and check URL contains expected part
            WebDriverWait(self.driver, timeout).until(
                lambda driver: self.expected_url_part in driver.current_url.lower()
            )
            
            # Additional check for dashboard elements
            return (self.expected_url_part in self.driver.current_url.lower() and
                   not "login" in self.driver.current_url.lower())
                   
        except Exception as e:
            self.logger.error(f"Dashboard page not loaded: {str(e)}")
            return False
    
    def wait_for_dashboard_load(self, timeout=15):
        """
        Wait for dashboard page to load completely
        
        Args:
            timeout: Maximum time to wait in seconds
            
        Returns:
            bool: True if dashboard loaded successfully
        """
        try:
            # Wait for URL to change from login page
            WebDriverWait(self.driver, timeout).until(
                lambda driver: "login" not in driver.current_url.lower()
            )
            
            self.logger.info("Dashboard page loaded successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load dashboard page: {str(e)}")
            return False
    
    def get_current_url(self):
        """
        Get current page URL
        
        Returns:
            str: Current URL
        """
        return self.driver.current_url
    
    def get_page_title(self):
        """
        Get the dashboard page title
        
        Returns:
            str: Page title
        """
        try:
            if self.is_displayed(self.DASHBOARD_TITLE):
                return self.get_text(self.DASHBOARD_TITLE)
            else:
                return self.driver.title
        except Exception as e:
            self.logger.error(f"Failed to get page title: {str(e)}")
            return self.driver.title
    
    def is_user_logged_in(self):
        """
        Check if user is logged in by looking for user profile elements
        
        Returns:
            bool: True if user appears to be logged in
        """
        try:
            # Check if we're not on login page and URL contains expected domain
            url_check = (self.expected_url_part in self.driver.current_url.lower() and
                        "login" not in self.driver.current_url.lower())
            
            return url_check
            
        except Exception as e:
            self.logger.error(f"Error checking login status: {str(e)}")
            return False
    
    def click_quality_calculators(self):
        """Click on Quality Calculators category"""
        try:
            self.logger.info("Clicking Quality Calculators")
            self.click(self.QUALITY_CALCULATORS)
        except Exception as e:
            self.logger.error(f"Failed to click Quality Calculators: {str(e)}")
            raise
    
    def click_environment_calculators(self):
        """Click on Environment Calculators category"""
        try:
            self.logger.info("Clicking Environment Calculators")
            self.click(self.ENVIRONMENT_CALCULATORS)
        except Exception as e:
            self.logger.error(f"Failed to click Environment Calculators: {str(e)}")
            raise
    
    def click_health_calculators(self):
        """Click on Health Calculators category"""
        try:
            self.logger.info("Clicking Health Calculators")
            self.click(self.HEALTH_CALCULATORS)
        except Exception as e:
            self.logger.error(f"Failed to click Health Calculators: {str(e)}")
            raise
    
    def click_safety_calculators(self):
        """Click on Safety Calculators category"""
        try:
            self.logger.info("Clicking Safety Calculators")
            self.click(self.SAFETY_CALCULATORS)
        except Exception as e:
            self.logger.error(f"Failed to click Safety Calculators: {str(e)}")
            raise
    
    def click_fire_calculators(self):
        """Click on Fire Calculators category"""
        try:
            self.logger.info("Clicking Fire Calculators")
            self.click(self.FIRE_CALCULATORS)
        except Exception as e:
            self.logger.error(f"Failed to click Fire Calculators: {str(e)}")
            raise
    
    def logout(self):
        """Perform logout operation"""
        try:
            self.logger.info("Attempting to logout")
            
            # Try to find and click logout link/button
            if self.is_displayed(self.LOGOUT_LINK):
                self.click(self.LOGOUT_LINK)
            elif self.is_displayed(self.LOGOUT_BUTTON):
                self.click(self.LOGOUT_BUTTON)
            else:
                self.logger.warning("Logout link/button not found")
                
        except Exception as e:
            self.logger.error(f"Failed to logout: {str(e)}")
            raise
    
    def get_calculator_categories(self):
        """
        Get list of available calculator categories
        
        Returns:
            list: List of calculator category names
        """
        try:
            categories = []
            category_elements = self.find_elements(self.CALCULATOR_CATEGORIES)
            
            for element in category_elements:
                categories.append(element.text.strip())
                
            return categories
            
        except Exception as e:
            self.logger.error(f"Failed to get calculator categories: {str(e)}")
            return []
    
    def is_navigation_menu_visible(self):
        """
        Check if navigation menu is visible
        
        Returns:
            bool: True if navigation menu is visible
        """
        try:
            return self.is_displayed(self.NAVIGATION_MENU)
        except Exception:
            return False
    
    def wait_for_element_visible(self, locator, timeout=10):
        """
        Wait for specific element to be visible
        
        Args:
            locator: Element locator tuple
            timeout: Maximum time to wait
            
        Returns:
            bool: True if element becomes visible
        """
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except Exception:
            return False
