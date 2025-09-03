"""
Quick diagnostic test to inspect QEHS login page elements
"""

import pytest
from src.core.base_test import BaseTest
from selenium.webdriver.common.by import By


class TestQEHSPageInspection(BaseTest):
    """Diagnostic test to inspect QEHS page elements"""
    
    def test_inspect_qehs_login_page(self):
        """Inspect QEHS login page to find correct locators"""
        # Navigate to the page
        self.driver.get("https://qehscalculators.pythonanywhere.com/login/")
        
        # Wait for page to load
        import time
        time.sleep(5)
        
        # Print page title and URL
        print(f"Page Title: {self.driver.title}")
        print(f"Current URL: {self.driver.current_url}")
        
        # Try to find common form elements by different selectors
        selectors_to_try = [
            (By.NAME, "email"),
            (By.NAME, "username"),
            (By.ID, "email"),
            (By.ID, "username"),
            (By.CSS_SELECTOR, "input[type='email']"),
            (By.CSS_SELECTOR, "input[type='text']"),
            (By.CSS_SELECTOR, "input[placeholder*='email']"),
            (By.CSS_SELECTOR, "input[placeholder*='Email']"),
            (By.XPATH, "//input[@type='email']"),
            (By.XPATH, "//input[@type='text']"),
            (By.TAG_NAME, "input"),
            (By.TAG_NAME, "form"),
        ]
        
        found_elements = []
        for selector_type, selector_value in selectors_to_try:
            try:
                elements = self.driver.find_elements(selector_type, selector_value)
                if elements:
                    for i, element in enumerate(elements):
                        found_elements.append({
                            'selector': f"{selector_type.replace('_', ' ').title()}: {selector_value}",
                            'tag': element.tag_name,
                            'type': element.get_attribute('type'),
                            'name': element.get_attribute('name'),
                            'id': element.get_attribute('id'),
                            'class': element.get_attribute('class'),
                            'placeholder': element.get_attribute('placeholder'),
                            'text': element.text
                        })
            except Exception as e:
                print(f"Error with selector {selector_type} {selector_value}: {str(e)}")
        
        # Print all found elements
        print("\n=== FOUND ELEMENTS ===")
        for i, elem in enumerate(found_elements):
            print(f"Element {i+1}:")
            for key, value in elem.items():
                if value:
                    print(f"  {key}: {value}")
            print()
        
        # Assert we found some elements
        assert len(found_elements) > 0, "Should find at least some elements on the page"
