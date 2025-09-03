"""
Main test runner script for the UI automation framework.
Supports both sequential and parallel test execution.
"""

import os
import sys
import argparse
import unittest
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.core.config_manager import config_manager
from src.core.test_executor import test_executor, TestResult
from src.core.logger import logger
from tests.test_login import LoginTests, LoginTestsParameterized


def setup_environment():
    """Setup test environment and directories."""
    logger.info("Setting up test environment...")
    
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
        logger.debug(f"Created directory: {directory}")
    
    # Load configuration if config file exists
    config_file = "config/config.json"
    if os.path.exists(config_file):
        config_manager.load_config(config_file)
        logger.info(f"Loaded configuration from: {config_file}")
    
    logger.info("Test environment setup completed")


def register_tests():
    """Register all test functions with the test executor."""
    logger.info("Registering test functions...")
    
    # Create test instances
    from tests.test_login import TestLogin
    login_tests = TestLogin()
    
    # Register individual test methods
    test_methods = [
        ('test_successful_login_with_valid_credentials', login_tests.test_successful_login_with_valid_credentials),
        ('test_login_with_invalid_credentials', login_tests.test_login_with_invalid_credentials),
        ('test_login_with_locked_user', login_tests.test_login_with_locked_user),
        ('test_login_with_empty_username', login_tests.test_login_with_empty_username),
        ('test_login_with_empty_password', login_tests.test_login_with_empty_password),
        ('test_login_with_empty_credentials', login_tests.test_login_with_empty_credentials),
        ('test_error_message_dismissal', login_tests.test_error_message_dismissal),
        ('test_login_form_field_clearing', login_tests.test_login_form_field_clearing),
        ('test_login_button_state', login_tests.test_login_button_state),
        ('test_login_page_elements_visibility', login_tests.test_login_page_elements_visibility),
        ('test_successful_logout_after_login', login_tests.test_successful_logout_after_login),
    ]
    
    for test_name, test_function in test_methods:
        test_executor.register_test(test_name, test_function)
    
    logger.info(f"Registered {len(test_methods)} test functions")


def run_pytest_suite(parallel: bool = False, test_filter: str = None, browser: str = None, headless: bool = False):
    """Run tests using pytest framework."""
    logger.info("Running tests using pytest framework...")
    
    import subprocess
    import sys
    
    # Build pytest command
    pytest_args = [
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--tb=short",
        "--html=reports/pytest_report.html",
        "--self-contained-html"
    ]
    
    # Add parallel execution if requested
    if parallel:
        threads = config_manager.get_config('test_execution.parallel_threads', 4)
        pytest_args.extend(["-n", str(threads)])
    
    # Add test filter if specified
    if test_filter:
        pytest_args.extend(["-k", test_filter])
    
    # Add browser option
    if browser:
        pytest_args.extend(["--browser", browser])
    
    # Add headless option
    if headless:
        pytest_args.append("--headless")
    
    # Add markers for better filtering
    pytest_args.extend(["-m", "not slow or slow"])  # Include all tests by default
    
    logger.info(f"Executing pytest command: {' '.join(pytest_args)}")
    
    try:
        result = subprocess.run(pytest_args, capture_output=False, text=True)
        return result.returncode == 0
    except Exception as e:
        logger.error(f"Error running pytest: {str(e)}")
        return False


def run_unittest_suite():
    """Run tests using unittest framework."""
    logger.info("Running tests using unittest framework...")
    
    import unittest
    from tests.test_login import TestLogin
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestLogin))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


def run_custom_executor(parallel: bool = False, test_filter: str = None):
    """Run tests using custom test executor."""
    logger.info(f"Running tests using custom executor (parallel: {parallel})...")
    
    # Get all registered tests
    registered_tests = list(test_executor.get_test_registry().keys())
    
    # Filter tests if specified
    if test_filter:
        registered_tests = [test for test in registered_tests if test_filter.lower() in test.lower()]
        logger.info(f"Filtered tests by '{test_filter}': {len(registered_tests)} tests")
    
    if not registered_tests:
        logger.error("No tests found to execute")
        return []
    
    logger.info(f"Executing {len(registered_tests)} tests...")
    
    # Execute tests
    results = test_executor.execute_tests(registered_tests, parallel=parallel)
    
    return results


def generate_summary_report(results):
    """Generate a summary report of test execution."""
    if not results:
        logger.warning("No test results to generate report")
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"reports/test_summary_{timestamp}.txt"
    
    total_tests = len(results)
    passed_tests = len([r for r in results if r.status == "PASSED"])
    failed_tests = len([r for r in results if r.status == "FAILED"])
    error_tests = len([r for r in results if r.status == "ERROR"])
    skipped_tests = len([r for r in results if r.status == "SKIPPED"])
    
    total_duration = sum(r.duration for r in results)
    
    with open(report_file, 'w') as f:
        f.write("UI AUTOMATION FRAMEWORK - TEST EXECUTION REPORT\n")
        f.write("=" * 55 + "\n")
        f.write(f"Execution Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total Tests: {total_tests}\n")
        f.write(f"Passed: {passed_tests}\n")
        f.write(f"Failed: {failed_tests}\n")
        f.write(f"Errors: {error_tests}\n")
        f.write(f"Skipped: {skipped_tests}\n")
        f.write(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%\n")
        f.write(f"Total Duration: {total_duration:.2f} seconds\n")
        f.write("=" * 55 + "\n\n")
        
        f.write("DETAILED RESULTS:\n")
        f.write("-" * 55 + "\n")
        
        for result in results:
            status_symbol = {
                "PASSED": "✅",
                "FAILED": "❌", 
                "ERROR": "💥",
                "SKIPPED": "⏭️"
            }.get(result.status, "❓")
            
            f.write(f"{status_symbol} {result.test_name:<40} | {result.status:<8} | {result.duration:>6.2f}s\n")
            
            if result.error_message:
                f.write(f"    Error: {result.error_message}\n")
        
        if failed_tests > 0 or error_tests > 0:
            f.write("\n" + "=" * 55 + "\n")
            f.write("FAILED/ERROR TEST DETAILS:\n")
            f.write("-" * 55 + "\n")
            
            for result in results:
                if result.status in ["FAILED", "ERROR"]:
                    f.write(f"\nTest: {result.test_name}\n")
                    f.write(f"Status: {result.status}\n")
                    f.write(f"Duration: {result.duration:.2f}s\n")
                    f.write(f"Error: {result.error_message}\n")
                    if result.stack_trace:
                        f.write(f"Stack Trace:\n{result.stack_trace}\n")
                    f.write("-" * 55 + "\n")
    
    logger.info(f"Test summary report generated: {report_file}")


def main():
    """Main entry point for test execution."""
    parser = argparse.ArgumentParser(description="UI Automation Framework Test Runner")
    parser.add_argument('--parallel', '-p', action='store_true', 
                       help='Run tests in parallel')
    parser.add_argument('--threads', '-t', type=int, default=4,
                       help='Number of parallel threads (default: 4)')
    parser.add_argument('--filter', '-f', type=str,
                       help='Filter tests by name (case insensitive)')
    parser.add_argument('--framework', '-fw', choices=['unittest', 'custom', 'pytest'], default='pytest',
                       help='Test framework to use (default: pytest)')
    parser.add_argument('--browser', '-b', type=str, default='chrome',
                       help='Browser to use (default: chrome)')
    parser.add_argument('--headless', action='store_true',
                       help='Run browser in headless mode')
    parser.add_argument('--config', '-c', type=str,
                       help='Path to configuration file')
    
    args = parser.parse_args()
    
    # Setup environment
    setup_environment()
    
    # Update configuration based on arguments
    if args.threads:
        config_manager.set_config('test_execution.parallel_threads', args.threads)
    
    if args.browser:
        config_manager.set_config('browser.default', args.browser)
    
    if args.headless:
        config_manager.set_config('browser.headless', True)
    
    if args.config and os.path.exists(args.config):
        config_manager.load_config(args.config)
    
    logger.info("Starting UI Automation Framework Test Execution")
    logger.info(f"Configuration: Browser={config_manager.get_config('browser.default')}, "
               f"Headless={config_manager.get_config('browser.headless')}, "
               f"Parallel={args.parallel}")
    
    start_time = datetime.now()
    
    try:
        if args.framework == 'unittest':
            # Run using unittest
            result = run_unittest_suite()
            logger.info(f"Tests completed. Failures: {len(result.failures)}, Errors: {len(result.errors)}")
        elif args.framework == 'pytest':
            # Run using pytest
            success = run_pytest_suite(
                parallel=args.parallel, 
                test_filter=args.filter, 
                browser=args.browser, 
                headless=args.headless
            )
            logger.info(f"Pytest execution {'completed successfully' if success else 'failed'}")
        else:
            # Run using custom executor
            register_tests()
            results = run_custom_executor(parallel=args.parallel, test_filter=args.filter)
            generate_summary_report(results)
    
    except KeyboardInterrupt:
        logger.info("Test execution interrupted by user")
    except Exception as e:
        logger.error(f"Test execution failed: {str(e)}")
        raise
    finally:
        end_time = datetime.now()
        total_duration = (end_time - start_time).total_seconds()
        logger.info(f"Total execution time: {total_duration:.2f} seconds")
        logger.info("UI Automation Framework Test Execution Completed")


if __name__ == "__main__":
    main()
