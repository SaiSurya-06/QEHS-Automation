"""
Quick demonstration script for the UI Automation Framework.
Shows basic usage and test execution.
"""

import os
import sys

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.core.config_manager import config_manager
from src.core.logger import logger
from src.core.driver_factory import driver_factory
from src.pages.login_page import LoginPage
from src.utils.test_data_provider import test_data_provider


def demo_basic_usage():
    """Demonstrate basic framework usage."""
    logger.info("🚀 Starting UI Automation Framework Demo")
    
    try:
        # 1. Configure the framework
        logger.info("📋 Step 1: Configuring framework...")
        config_manager.set_config('browser.headless', False)  # Run headed for demo
        
        # 2. Get test data
        logger.info("📋 Step 2: Getting test data...")
        test_data = test_data_provider.get_test_data('login_valid', 'static')
        logger.info(f"Test data: {test_data}")
        
        # 3. Create WebDriver
        logger.info("📋 Step 3: Creating WebDriver...")
        driver = driver_factory.create_driver('chrome')
        
        # 4. Create page object and perform actions
        logger.info("📋 Step 4: Performing login test...")
        login_page = LoginPage(driver)
        
        # Navigate to login page
        login_page.navigate_to_login_page()
        
        # Verify page loaded
        if login_page.is_page_loaded():
            logger.info("✅ Login page loaded successfully")
        else:
            logger.error("❌ Login page failed to load")
            return
        
        # Perform login
        login_page.login(test_data['username'], test_data['password'])
        
        # Check for success (should redirect to inventory page)
        import time
        time.sleep(2)  # Wait for page transition
        
        current_url = driver.current_url
        if 'inventory.html' in current_url:
            logger.info("✅ Login successful - redirected to inventory page")
        else:
            logger.info("ℹ️ Login might have failed or page didn't redirect")
            
        logger.info("📋 Step 5: Taking screenshot...")
        driver.save_screenshot("demo_screenshot.png")
        logger.info("📷 Screenshot saved as 'demo_screenshot.png'")
        
    except Exception as e:
        logger.error(f"❌ Demo failed: {str(e)}")
    finally:
        # Cleanup
        logger.info("📋 Step 6: Cleaning up...")
        if 'driver' in locals():
            driver.quit()
        logger.info("🏁 Demo completed")


def demo_pytest_execution():
    """Demonstrate pytest execution commands."""
    logger.info("🚀 Pytest Execution Demo")
    
    print("\nPytest Execution Examples:")
    print("-" * 40)
    print("1. Run all login tests:")
    print("   python run_pytest.py --tests tests/test_login.py")
    print()
    print("2. Run smoke tests only:")
    print("   python run_pytest.py --markers smoke")
    print()
    print("3. Run tests in parallel:")
    print("   python run_pytest.py --parallel --workers 4")
    print()
    print("4. Run with HTML report:")
    print("   python run_pytest.py --html --coverage")
    print()
    print("5. Run specific test method:")
    print("   pytest tests/test_login.py::TestLogin::test_successful_login_with_valid_credentials -v")
    print()
    print("6. Run with keyword filter:")
    print("   python run_pytest.py --keywords 'valid_credentials'")


def demo_parallel_execution():
    """Demonstrate parallel test execution capability."""
    logger.info("🚀 Starting Parallel Execution Demo")
    
    print("\nParallel Execution Examples:")
    print("-" * 40)
    print("1. Pytest parallel execution:")
    print("   python run_pytest.py --parallel --workers 4")
    print()
    print("2. Custom framework parallel execution:")
    print("   python run_tests.py --framework custom --parallel --threads 4")
    print()
    print("3. Direct pytest with xdist:")
    print("   pytest tests/ -n 4 -v")
    print()
    print("4. Pytest with specific markers in parallel:")
    print("   python run_pytest.py --markers 'login and not slow' --parallel")


if __name__ == "__main__":
    print("UI Automation Framework - Quick Demo")
    print("=" * 40)
    print("1. Basic Usage Demo")
    print("2. Run Login Tests with Pytest")
    print("3. Show Parallel Execution Commands") 
    print("4. Exit")
    
    choice = input("Enter your choice (1-4): ").strip()
    
    if choice == "1":
        demo_basic_usage()
    elif choice == "2":
        demo_pytest_execution()
    elif choice == "3":
        demo_parallel_execution()
    elif choice == "4":
        print("Goodbye!")
    else:
        print("Invalid choice!")
        
    print("\nFor full test execution options:")
    print("python run_pytest.py --help")
    print("python run_tests.py --help")
