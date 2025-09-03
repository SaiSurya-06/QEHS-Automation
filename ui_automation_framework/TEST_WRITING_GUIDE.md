# 📚 Test Case Writing Guide for Beginners

Welcome to the UI Automation Framework! This guide will teach you how to write test cases from scratch, even if you're new to automation testing.

## 🎯 Table of Contents

1. [Getting Started](#getting-started)
2. [Understanding the Framework Structure](#understanding-the-framework-structure)
3. [Writing Your First Test Case](#writing-your-first-test-case)
4. [Page Object Model Basics](#page-object-model-basics)
5. [Common Test Patterns](#common-test-patterns)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Topics](#advanced-topics)

---

## 🚀 Getting Started

### Prerequisites
Before writing test cases, make sure you have:
- Python 3.8+ installed
- All dependencies installed (`pip install -r requirements.txt`)
- Basic understanding of Python syntax
- Chrome browser installed (for WebDriver)

### Quick Start
1. Navigate to the framework directory
2. Run an existing test to verify setup:
   ```bash
   python run_pytest.py --tests tests/test_login.py --markers smoke
   ```

---

## 📁 Understanding the Framework Structure

```
ui_automation_framework/
├── src/
│   ├── core/                 # Framework core components
│   │   ├── base_test.py     # Base class for all tests
│   │   ├── base_page.py     # Base class for page objects
│   │   └── ...
│   ├── pages/               # Page Object classes
│   │   ├── login_page.py    # Login page interactions
│   │   ├── inventory_page.py # Inventory page interactions
│   │   └── ...
│   └── utils/               # Utility classes
├── tests/                   # Your test files go here
│   ├── test_login.py       # Login test examples
│   └── ...
├── config/                  # Configuration files
└── reports/                 # Test reports and screenshots
```

### Key Components:
- **Tests** (`tests/`): Your test case files
- **Page Objects** (`src/pages/`): Classes representing web pages
- **Base Classes** (`src/core/`): Common functionality for tests and pages
- **Configuration** (`config/`): Settings and test data

---

## ✍️ Writing Your First Test Case

### Step 1: Create a Test File

Create a new file in the `tests/` directory. For example, `test_my_first_test.py`:

```python
"""
My first test case - A beginner's example
"""

import pytest
from src.core.base_test import BaseTest
from src.utils.test_data_provider import test_data_provider


class TestMyFirstTest(BaseTest):
    """My first test class"""
    
    def test_login_page_loads(self):
        """Test that the login page loads successfully"""
        # Step 1: Navigate to the login page
        self.navigate_to_login_page()
        
        # Step 2: Verify the page loaded
        assert self.login_page.is_page_loaded(), "Login page should load successfully"
        
        # Step 3: Check that the login button is visible
        assert self.login_page.is_displayed(self.login_page.LOGIN_BUTTON), "Login button should be visible"
        
        print("✅ Test passed: Login page loaded successfully!")
```

### Step 2: Run Your Test

```bash
python run_pytest.py --tests tests/test_my_first_test.py -v
```

### What Happened?

1. **Import statements**: We imported the necessary classes
2. **Test class**: Inherited from `BaseTest` which provides common functionality
3. **Test method**: Started with `test_` (pytest requirement)
4. **Page navigation**: Used built-in method to navigate to login page
5. **Assertions**: Used `assert` to verify expected behavior
6. **Logging**: Added print statement for confirmation

---

## 🏗️ Page Object Model Basics

### What is Page Object Model?

Page Object Model (POM) is a design pattern that creates a separate class for each web page. This makes tests more maintainable and reusable.

### Example: Understanding the Login Page

```python
# This is how the LoginPage class is structured (simplified)
class LoginPage(BasePage):
    # Locators - How to find elements on the page
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    
    # Actions - What you can do on this page
    def enter_username(self, username):
        """Type username into the username field"""
        self.send_keys(self.USERNAME_INPUT, username)
    
    def enter_password(self, password):
        """Type password into the password field"""
        self.send_keys(self.PASSWORD_INPUT, password)
    
    def click_login_button(self):
        """Click the login button"""
        self.click(self.LOGIN_BUTTON)
```

### Using Page Objects in Tests

```python
def test_successful_login(self):
    """Test logging in with valid credentials"""
    # Get test data
    username = "standard_user"
    password = "secret_sauce"
    
    # Navigate to login page
    self.navigate_to_login_page()
    
    # Perform login actions
    self.login_page.enter_username(username)
    self.login_page.enter_password(password)
    self.login_page.click_login_button()
    
    # Verify successful login
    assert self.inventory_page.is_page_loaded(), "Should redirect to inventory page"
```

---

## 🎨 Common Test Patterns

### Pattern 1: Basic Page Interaction Test

```python
def test_form_filling(self):
    """Test filling out a form"""
    # Navigate to page
    self.navigate_to_login_page()
    
    # Fill form fields
    self.login_page.enter_username("test_user")
    self.login_page.enter_password("test_password")
    
    # Verify form was filled
    assert self.login_page.get_username_field_value() == "test_user"
    assert self.login_page.get_password_field_value() == "test_password"
```

### Pattern 2: Error Message Validation

```python
def test_invalid_login_shows_error(self):
    """Test that invalid login shows an error message"""
    # Navigate and attempt invalid login
    self.navigate_to_login_page()
    self.login_page.login("invalid_user", "wrong_password")
    
    # Verify error message appears
    assert self.login_page.is_error_displayed(), "Error message should be shown"
    
    # Check specific error text
    error_text = self.login_page.get_error_message()
    expected_error = "Username and password do not match"
    assert expected_error in error_text, f"Error should contain '{expected_error}'"
```

### Pattern 3: Data-Driven Testing

```python
@pytest.mark.parametrize("username,password,expected_result", [
    ("standard_user", "secret_sauce", "success"),
    ("locked_out_user", "secret_sauce", "locked"),
    ("invalid_user", "wrong_password", "invalid"),
])
def test_login_scenarios(self, username, password, expected_result):
    """Test multiple login scenarios with different data"""
    self.navigate_to_login_page()
    self.login_page.login(username, password)
    
    if expected_result == "success":
        assert self.inventory_page.is_page_loaded()
    elif expected_result == "locked":
        assert "locked out" in self.login_page.get_error_message().lower()
    elif expected_result == "invalid":
        assert "do not match" in self.login_page.get_error_message().lower()
```

### Pattern 4: Element Visibility Testing

```python
def test_page_elements_are_visible(self):
    """Test that all required page elements are visible"""
    self.navigate_to_login_page()
    
    # List of elements that should be visible
    required_elements = [
        (self.login_page.USERNAME_INPUT, "Username field"),
        (self.login_page.PASSWORD_INPUT, "Password field"),
        (self.login_page.LOGIN_BUTTON, "Login button"),
    ]
    
    # Check each element
    for locator, description in required_elements:
        assert self.login_page.is_displayed(locator), f"{description} should be visible"
```

---

## ✅ Best Practices

### 1. Test Naming Conventions

```python
# ✅ Good: Descriptive test names
def test_user_can_login_with_valid_credentials(self):
def test_error_message_appears_when_username_is_empty(self):
def test_logout_button_redirects_to_login_page(self):

# ❌ Bad: Vague test names
def test_login(self):
def test_error(self):
def test_button(self):
```

### 2. Use Meaningful Assertions

```python
# ✅ Good: Clear assertion messages
assert self.login_page.is_page_loaded(), "Login page should load after navigation"
assert username_field.is_displayed(), "Username field must be visible to users"

# ❌ Bad: No assertion messages
assert self.login_page.is_page_loaded()
assert username_field.is_displayed()
```

### 3. Test Data Management

```python
# ✅ Good: Use test data provider
def test_login_with_valid_user(self):
    test_data = test_data_provider.get_test_data('login_valid', 'static')
    self.perform_login(test_data['username'], test_data['password'])

# ✅ Good: Define test data at method level
def test_login_with_specific_user(self):
    username = "standard_user"
    password = "secret_sauce"
    self.perform_login(username, password)

# ❌ Bad: Hardcoded values everywhere
def test_login(self):
    self.login_page.enter_username("standard_user")
    self.login_page.enter_password("secret_sauce")
```

### 4. Organize Tests Logically

```python
class TestLoginFunctionality(BaseTest):
    """Tests for login page functionality"""
    
    def test_successful_login(self):
        """Test successful login flow"""
        pass
    
    def test_failed_login(self):
        """Test failed login handling"""
        pass
        
    def test_logout(self):
        """Test logout functionality"""
        pass

class TestInventoryPage(BaseTest):
    """Tests for inventory page functionality"""
    
    def test_products_display(self):
        """Test that products are displayed correctly"""
        pass
```

### 5. Use Pytest Markers

```python
@pytest.mark.smoke
def test_critical_login_flow(self):
    """Critical test that must always pass"""
    pass

@pytest.mark.slow
def test_comprehensive_user_journey(self):
    """Test that takes longer to execute"""
    pass

@pytest.mark.regression
def test_edge_case_scenario(self):
    """Test for regression scenarios"""
    pass
```

---

## 🛠️ Troubleshooting

### Common Issues and Solutions

#### 1. Element Not Found Error
```python
# Problem: Element not found
selenium.common.exceptions.NoSuchElementException

# Solution: Add explicit waits
def test_with_proper_wait(self):
    self.navigate_to_login_page()
    # Wait for element to be visible before interacting
    self.login_page.wait_for_element_visible(self.login_page.USERNAME_INPUT, timeout=10)
    self.login_page.enter_username("test_user")
```

#### 2. Test Runs Too Fast
```python
# Problem: Test fails because page hasn't loaded
# Solution: Use proper waits and verifications

def test_with_proper_verification(self):
    self.navigate_to_login_page()
    # Verify page is fully loaded before proceeding
    assert self.login_page.wait_for_login_form(), "Login form should be ready"
    self.login_page.login("user", "pass")
```

#### 3. Flaky Tests
```python
# Problem: Test sometimes passes, sometimes fails
# Solution: Make tests more robust

def test_robust_login(self):
    self.navigate_to_login_page()
    
    # Wait for page to be completely ready
    assert self.login_page.is_page_loaded()
    
    # Scroll to element if needed
    self.login_page.scroll_to_element(self.login_page.LOGIN_BUTTON)
    
    # Perform actions with retries built into framework
    self.login_page.login("standard_user", "secret_sauce")
    
    # Wait for result page
    assert self.inventory_page.wait_for_inventory_load()
```

### Debug Tips

1. **Add Print Statements**:
   ```python
   def test_debug_example(self):
       print("🔍 Starting login test")
       self.navigate_to_login_page()
       print(f"🔍 Current URL: {self.driver.current_url}")
       print(f"🔍 Page title: {self.driver.title}")
   ```

2. **Take Screenshots**:
   ```python
   def test_with_screenshot(self):
       self.navigate_to_login_page()
       # Take screenshot for debugging
       self.driver.save_screenshot("debug_login_page.png")
   ```

3. **Use Pytest's Built-in Debugging**:
   ```bash
   # Run test with debugger
   python run_pytest.py --tests tests/my_test.py --pdb
   ```

---

## 🚀 Advanced Topics

### 1. Creating Custom Page Objects

When you need to test a new page, create a new page object:

```python
# File: src/pages/my_new_page.py
from selenium.webdriver.common.by import By
from src.core.base_page import BasePage

class MyNewPage(BasePage):
    """Page object for My New Page"""
    
    # Define locators
    TITLE = (By.CSS_SELECTOR, "h1.page-title")
    SUBMIT_BUTTON = (By.ID, "submit-btn")
    
    def __init__(self, driver):
        super().__init__(driver)
        self.url = "https://example.com/my-new-page"
    
    def is_page_loaded(self):
        """Check if page is loaded"""
        return self.is_displayed(self.TITLE)
    
    def click_submit(self):
        """Click the submit button"""
        self.click(self.SUBMIT_BUTTON)
```

### 2. Using Custom Test Data

```python
# Create test-specific data
def test_with_custom_data(self):
    """Test with custom test data"""
    # Option 1: Define in test
    test_data = {
        'username': 'my_test_user',
        'password': 'my_test_password',
        'expected_message': 'Welcome!'
    }
    
    # Option 2: Use data provider
    test_data = test_data_provider.get_test_data('my_custom_test', 'static')
    
    # Use the data
    self.login_page.login(test_data['username'], test_data['password'])
```

### 3. Running Tests in Different Environments

```python
# Update configuration for different environments
@pytest.fixture
def set_test_environment(request):
    """Set up test environment"""
    env = request.config.getoption("--env", default="staging")
    
    if env == "production":
        config_manager.set_config('urls.base_url', 'https://prod.example.com')
    elif env == "staging":
        config_manager.set_config('urls.base_url', 'https://staging.example.com')
```

---

## 📝 Quick Reference

### Common Assertions
```python
# Page verification
assert page.is_page_loaded(), "Page should load"

# Element visibility
assert page.is_displayed(locator), "Element should be visible"

# Text verification
assert page.get_text(locator) == "Expected Text", "Text should match"

# URL verification
assert "expected-url" in driver.current_url, "URL should contain expected part"

# Error message verification
assert page.is_error_displayed(), "Error should be shown"
```

### Common Page Actions
```python
# Click elements
page.click(locator)

# Enter text
page.send_keys(locator, "text")

# Get text
text = page.get_text(locator)

# Wait for elements
page.wait_for_element_visible(locator, timeout=10)

# Scroll to element
page.scroll_to_element(locator)
```

### Running Tests
```python
# Run single test
python run_pytest.py --tests tests/my_test.py::TestClass::test_method

# Run with markers
python run_pytest.py --markers smoke

# Run with keywords
python run_pytest.py --keywords "login"

# Run in parallel
python run_pytest.py --parallel --workers 4
```

---

## 🎉 Congratulations!

You now have the knowledge to write effective test cases! Start with simple tests and gradually work your way up to more complex scenarios. Remember:

1. **Start Simple**: Begin with basic page loading and element visibility tests
2. **Be Descriptive**: Use clear test names and assertion messages
3. **Follow Patterns**: Use the common patterns provided as templates
4. **Test Incrementally**: Write one test at a time and run it before moving on
5. **Ask for Help**: Use the troubleshooting section when you get stuck

Happy testing! 🚀

---

## 📞 Need Help?

- Check the main [README.md](README.md) for framework overview
- Look at existing tests in `tests/test_login.py` for examples
- Review page objects in `src/pages/` for interaction patterns
- Run `python run_pytest.py --help` for command options
