"""
QEHS Calculators Login Page Object

This module contains the page object for QEHS Calculators login page.
It follows the Page Object Model design pattern and SOLID principles.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from src.core.base_page import BasePage
from src.core.logger import logger


class QEHSLoginPage(BasePage):
    """
    Page Object for QEHS Calculators Login Page
    
    This class represents the login page of QEHS Calculators website
    and provides methods to interact with login form elements.
    """
    
    # Page locators following naming convention
    EMAIL_INPUT = (By.CSS_SELECTOR, "input[type='email']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[type='password']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    SIGNUP_LINK = (By.LINK_TEXT, "Sign Up")
    FORGOT_PASSWORD_LINK = (By.LINK_TEXT, "Forgot Password?")
    HOME_LINK = (By.LINK_TEXT, "Home")
    LOGIN_FORM = (By.TAG_NAME, "form")
    PAGE_TITLE = (By.TAG_NAME, "h1")
    ERROR_MESSAGE = (By.CSS_SELECTOR, ".alert, .error, .message")
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, ".alert-success, .success")
    
    def __init__(self, driver):
        """
        Initialize QEHS Login Page
        
        Args:
            driver: WebDriver instance
        """
        super().__init__(driver)
        self.url = "https://qehscalculators.pythonanywhere.com/login/"
        self.logger = logger
        
    def navigate_to_page(self):
        """Navigate to QEHS login page"""
        self.logger.info(f"Navigating to QEHS login page: {self.url}")
        self.driver.get(self.url)
        self.wait_for_page_load()
        
    def wait_for_page_load(self, timeout=10):
        """
        Wait for the login page to load completely
        
        Args:
            timeout: Maximum time to wait in seconds
            
        Returns:
            bool: True if page loaded successfully
        """
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(self.LOGIN_FORM)
            )
            self.logger.info("QEHS login page loaded successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to load QEHS login page: {str(e)}")
            return False
    
    def is_page_loaded(self):
        """
        Check if the login page is loaded
        
        Returns:
            bool: True if page is loaded
        """
        try:
            return (self.is_displayed(self.EMAIL_INPUT) and 
                   self.is_displayed(self.PASSWORD_INPUT) and 
                   self.is_displayed(self.LOGIN_BUTTON))
        except Exception as e:
            self.logger.error(f"Error checking if page is loaded: {str(e)}")
            return False
    
    def enter_email(self, email):
        """
        Enter email in the email field
        
        Args:
            email: Email address to enter
        """
        try:
            self.logger.info(f"Entering email: {email}")
            self.send_keys(self.EMAIL_INPUT, email)
        except Exception as e:
            self.logger.error(f"Failed to enter email: {str(e)}")
            raise
    
    def enter_password(self, password):
        """
        Enter password in the password field
        
        Args:
            password: Password to enter
        """
        try:
            self.logger.info("Entering password")
            self.send_keys(self.PASSWORD_INPUT, password)
        except Exception as e:
            self.logger.error(f"Failed to enter password: {str(e)}")
            raise
    
    def click_login_button(self):
        """Click the login button"""
        try:
            self.logger.info("Clicking login button")
            self.click(self.LOGIN_BUTTON)
        except Exception as e:
            self.logger.error(f"Failed to click login button: {str(e)}")
            raise
    
    def login(self, email, password):
        """
        Perform complete login operation
        
        Args:
            email: Email address
            password: Password
        """
        try:
            self.logger.info(f"Performing login with email: {email}")
            self.enter_email(email)
            self.enter_password(password)
            self.click_login_button()
        except Exception as e:
            self.logger.error(f"Login failed: {str(e)}")
            raise
    
    def click_signup_link(self):
        """Click the Sign Up link"""
        try:
            self.logger.info("Clicking Sign Up link")
            self.click(self.SIGNUP_LINK)
        except Exception as e:
            self.logger.error(f"Failed to click Sign Up link: {str(e)}")
            raise
    
    def click_forgot_password_link(self):
        """Click the Forgot Password link"""
        try:
            self.logger.info("Clicking Forgot Password link")
            self.click(self.FORGOT_PASSWORD_LINK)
        except Exception as e:
            self.logger.error(f"Failed to click Forgot Password link: {str(e)}")
            raise
    
    def click_home_link(self):
        """Click the Home link"""
        try:
            self.logger.info("Clicking Home link")
            self.click(self.HOME_LINK)
        except Exception as e:
            self.logger.error(f"Failed to click Home link: {str(e)}")
            raise
    
    def get_page_title(self):
        """
        Get the page title text
        
        Returns:
            str: Page title text
        """
        try:
            return self.get_text(self.PAGE_TITLE)
        except Exception as e:
            self.logger.error(f"Failed to get page title: {str(e)}")
            return ""
    
    def is_error_displayed(self):
        """
        Check if error message is displayed
        
        Returns:
            bool: True if error message is visible
        """
        try:
            return self.is_displayed(self.ERROR_MESSAGE)
        except Exception:
            return False
    
    def get_error_message(self):
        """
        Get error message text
        
        Returns:
            str: Error message text
        """
        try:
            if self.is_error_displayed():
                return self.get_text(self.ERROR_MESSAGE)
            return ""
        except Exception as e:
            self.logger.error(f"Failed to get error message: {str(e)}")
            return ""
    
    def is_success_message_displayed(self):
        """
        Check if success message is displayed
        
        Returns:
            bool: True if success message is visible
        """
        try:
            return self.is_displayed(self.SUCCESS_MESSAGE)
        except Exception:
            return False
    
    def get_email_field_value(self):
        """
        Get current value in email field
        
        Returns:
            str: Current email field value
        """
        try:
            return self.get_attribute_value(self.EMAIL_INPUT, "value")
        except Exception as e:
            self.logger.error(f"Failed to get email field value: {str(e)}")
            return ""
    
    def get_password_field_value(self):
        """
        Get current value in password field
        
        Returns:
            str: Current password field value
        """
        try:
            return self.get_attribute_value(self.PASSWORD_INPUT, "value")
        except Exception as e:
            self.logger.error(f"Failed to get password field value: {str(e)}")
            return ""
    
    def clear_email_field(self):
        """Clear the email field"""
        try:
            self.logger.info("Clearing email field")
            element = self.find_element(self.EMAIL_INPUT)
            element.clear()
        except Exception as e:
            self.logger.error(f"Failed to clear email field: {str(e)}")
            raise
    
    def clear_password_field(self):
        """Clear the password field"""
        try:
            self.logger.info("Clearing password field")
            element = self.find_element(self.PASSWORD_INPUT)
            element.clear()
        except Exception as e:
            self.logger.error(f"Failed to clear password field: {str(e)}")
            raise
    
    def is_login_button_enabled(self):
        """
        Check if login button is enabled
        
        Returns:
            bool: True if login button is enabled
        """
        try:
            return self.is_element_enabled(self.LOGIN_BUTTON)
        except Exception as e:
            self.logger.error(f"Failed to check login button status: {str(e)}")
            return False
    
    def wait_for_login_completion(self, timeout=10):
        """
        Wait for login to complete (URL change or success message)
        
        Args:
            timeout: Maximum time to wait in seconds
            
        Returns:
            bool: True if login appears to be successful
        """
        try:
            # Wait for either URL change (successful login) or error message
            current_url = self.driver.current_url
            WebDriverWait(self.driver, timeout).until(
                lambda driver: (
                    driver.current_url != current_url or
                    self.is_error_displayed() or
                    self.is_success_message_displayed()
                )
            )
            
            # Check if we're still on login page (failed login)
            if self.driver.current_url == current_url and self.is_error_displayed():
                self.logger.warning("Login failed - still on login page with error")
                return False
            
            self.logger.info("Login completion detected")
            return True
            
        except Exception as e:
            self.logger.error(f"Timeout waiting for login completion: {str(e)}")
            return False
