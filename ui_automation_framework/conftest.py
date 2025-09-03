"""
pytest configuration and shared fixtures.
"""

import pytest
import os
import sys
from datetime import datetime

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.core.config_manager import config_manager
from src.core.logger import logger
from src.utils.test_data_provider import test_data_provider


def pytest_configure(config):
    """Configure pytest settings."""
    # Setup test environment
    setup_test_environment()
    
    # Load configuration
    config_file = "config/config.json"
    if os.path.exists(config_file):
        config_manager.load_config(config_file)
        logger.info(f"Loaded configuration from: {config_file}")


def pytest_unconfigure(config):
    """Cleanup after all tests."""
    logger.info("pytest execution completed")


def setup_test_environment():
    """Setup test environment and directories."""
    logger.info("Setting up pytest test environment...")
    
    # Create necessary directories
    directories = [
        "logs",
        "screenshots",
        "screenshots/failures", 
        "reports",
        "test_data"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    logger.info("Test environment setup completed")


@pytest.fixture(scope="session")
def test_config():
    """Session-scoped fixture for test configuration."""
    return config_manager


@pytest.fixture(scope="session")
def test_data():
    """Session-scoped fixture for test data provider."""
    return test_data_provider


@pytest.fixture(scope="function")
def login_test_data(test_data):
    """Function-scoped fixture for login test data."""
    return {
        'valid': test_data.get_test_data('login_valid', 'static'),
        'invalid': test_data.get_test_data('login_invalid', 'static'),
        'locked': test_data.get_test_data('login_locked_user', 'static'),
        'empty_username': test_data.get_test_data('login_empty_username', 'static'),
        'empty_password': test_data.get_test_data('login_empty_password', 'static'),
        'empty_credentials': test_data.get_test_data('login_empty_credentials', 'static'),
    }


@pytest.fixture(scope="function")
def expected_messages(test_data):
    """Function-scoped fixture for expected error messages."""
    return test_data.get_test_data('expected_messages', 'static')


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test results for screenshot on failure."""
    outcome = yield
    rep = outcome.get_result()
    
    # Set test result in the test instance for screenshot capture
    if rep.when == "call":
        test_instance = getattr(item, 'instance', None)
        if test_instance:
            test_instance._pytest_current_test_failed = rep.failed


def pytest_runtest_setup(item):
    """Hook called before each test runs."""
    test_name = item.name
    logger.info(f"🚀 Starting test: {test_name}")


def pytest_runtest_teardown(item, nextitem):
    """Hook called after each test runs."""
    test_name = item.name
    logger.info(f"🏁 Completed test: {test_name}")


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add custom markers."""
    for item in items:
        # Add markers based on test path and name
        if "test_login" in item.nodeid:
            item.add_marker(pytest.mark.login)
            item.add_marker(pytest.mark.ui)
            item.add_marker(pytest.mark.saucedemo)
        
        # Mark slow tests
        if "logout" in item.name or "multiple" in item.name:
            item.add_marker(pytest.mark.slow)
        
        # Mark smoke tests
        if "successful_login" in item.name:
            item.add_marker(pytest.mark.smoke)


@pytest.fixture(scope="function")
def browser_config(test_config):
    """Fixture for browser configuration."""
    return {
        'browser': test_config.get_config('browser.default', 'chrome'),
        'headless': test_config.get_config('browser.headless', False),
        'window_size': test_config.get_config('browser.window_size', '1920,1080')
    }


# Custom pytest command line options
def pytest_addoption(parser):
    """Add custom command line options."""
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        help="Browser to use for testing (chrome, firefox, edge)"
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode"
    )
    parser.addoption(
        "--parallel-workers",
        action="store",
        default="auto",
        help="Number of parallel workers for pytest-xdist"
    )


@pytest.fixture(scope="session")
def cmdline_browser(request):
    """Fixture to get browser from command line."""
    return request.config.getoption("--browser")


@pytest.fixture(scope="session")
def cmdline_headless(request):
    """Fixture to get headless mode from command line."""
    return request.config.getoption("--headless")


def pytest_sessionstart(session):
    """Called after the Session object has been created."""
    logger.info("=" * 60)
    logger.info("PYTEST SESSION STARTED")
    logger.info(f"Test session started at: {datetime.now()}")
    logger.info("=" * 60)


def pytest_sessionfinish(session, exitstatus):
    """Called after whole test run finished."""
    logger.info("=" * 60)
    logger.info("PYTEST SESSION FINISHED")
    logger.info(f"Test session finished at: {datetime.now()}")
    logger.info(f"Exit status: {exitstatus}")
    logger.info("=" * 60)


# Pytest markers for better test organization
pytest_plugins = []
