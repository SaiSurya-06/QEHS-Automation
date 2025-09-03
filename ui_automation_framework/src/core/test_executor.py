"""
Test executor implementation with parallel execution support.
Following Command Pattern for test execution and Observer Pattern for reporting.
"""

import concurrent.futures
import threading
import time
import traceback
from typing import List, Dict, Any, Callable, Optional
from dataclasses import dataclass
from datetime import datetime
from src.core.interfaces import ITestExecutor
from src.core.logger import logger
from src.core.config_manager import config_manager


@dataclass
class TestResult:
    """Data class for test execution results."""
    test_name: str
    status: str  # PASSED, FAILED, SKIPPED, ERROR
    start_time: datetime
    end_time: datetime
    duration: float
    error_message: str = ""
    stack_trace: str = ""
    thread_id: int = 0
    screenshots: List[str] = None
    
    def __post_init__(self):
        if self.screenshots is None:
            self.screenshots = []


class TestExecutionObserver:
    """Observer interface for test execution events."""
    
    def on_test_start(self, test_name: str, thread_id: int) -> None:
        """Called when a test starts execution."""
        pass
    
    def on_test_complete(self, result: TestResult) -> None:
        """Called when a test completes execution."""
        pass
    
    def on_execution_start(self, total_tests: int) -> None:
        """Called when test execution starts."""
        pass
    
    def on_execution_complete(self, results: List[TestResult]) -> None:
        """Called when all tests complete execution."""
        pass


class TestExecutor(ITestExecutor):
    """Test executor with parallel execution capabilities."""
    
    def __init__(self):
        self._observers: List[TestExecutionObserver] = []
        self._test_registry: Dict[str, Callable] = {}
        self._thread_local = threading.local()
        self._results_lock = threading.Lock()
        self._execution_results: List[TestResult] = []
    
    def register_test(self, test_name: str, test_function: Callable) -> None:
        """Register a test function."""
        self._test_registry[test_name] = test_function
        logger.debug(f"Registered test: {test_name}")
    
    def add_observer(self, observer: TestExecutionObserver) -> None:
        """Add test execution observer."""
        self._observers.append(observer)
    
    def remove_observer(self, observer: TestExecutionObserver) -> None:
        """Remove test execution observer."""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def execute_tests(self, test_suite: List[str], parallel: bool = False) -> List[TestResult]:
        """Execute test suite and return results."""
        self._execution_results.clear()
        
        # Notify observers of execution start
        for observer in self._observers:
            observer.on_execution_start(len(test_suite))
        
        logger.info(f"Starting execution of {len(test_suite)} tests (parallel: {parallel})")
        
        if parallel:
            results = self._execute_parallel(test_suite)
        else:
            results = self._execute_sequential(test_suite)
        
        # Notify observers of execution completion
        for observer in self._observers:
            observer.on_execution_complete(results)
        
        logger.info(f"Test execution completed. Total tests: {len(results)}")
        self._log_execution_summary(results)
        
        return results
    
    def _execute_sequential(self, test_suite: List[str]) -> List[TestResult]:
        """Execute tests sequentially."""
        results = []
        
        for test_name in test_suite:
            result = self._execute_single_test(test_name)
            results.append(result)
        
        return results
    
    def _execute_parallel(self, test_suite: List[str]) -> List[TestResult]:
        """Execute tests in parallel using thread pool."""
        max_workers = config_manager.get_config('test_execution.parallel_threads', 4)
        
        logger.info(f"Executing tests in parallel with {max_workers} threads")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tests for execution
            future_to_test = {
                executor.submit(self._execute_single_test, test_name): test_name 
                for test_name in test_suite
            }
            
            results = []
            for future in concurrent.futures.as_completed(future_to_test):
                test_name = future_to_test[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error in test execution for {test_name}: {str(e)}")
                    # Create error result
                    error_result = TestResult(
                        test_name=test_name,
                        status="ERROR",
                        start_time=datetime.now(),
                        end_time=datetime.now(),
                        duration=0.0,
                        error_message=str(e),
                        stack_trace=traceback.format_exc(),
                        thread_id=threading.current_thread().ident
                    )
                    results.append(error_result)
        
        # Sort results by test name for consistent output
        results.sort(key=lambda x: x.test_name)
        return results
    
    def _execute_single_test(self, test_name: str) -> TestResult:
        """Execute a single test and return result."""
        thread_id = threading.current_thread().ident
        start_time = datetime.now()
        
        # Notify observers of test start
        for observer in self._observers:
            observer.on_test_start(test_name, thread_id)
        
        logger.log_test_start(test_name)
        
        test_function = self._test_registry.get(test_name)
        if not test_function:
            error_msg = f"Test function not found: {test_name}"
            logger.error(error_msg)
            return TestResult(
                test_name=test_name,
                status="ERROR",
                start_time=start_time,
                end_time=datetime.now(),
                duration=0.0,
                error_message=error_msg,
                thread_id=thread_id
            )
        
        try:
            # Execute test with retry logic
            retry_count = config_manager.get_config('test_execution.retry_count', 2)
            last_exception = None
            
            for attempt in range(retry_count + 1):
                try:
                    test_function()
                    end_time = datetime.now()
                    duration = (end_time - start_time).total_seconds()
                    
                    result = TestResult(
                        test_name=test_name,
                        status="PASSED",
                        start_time=start_time,
                        end_time=end_time,
                        duration=duration,
                        thread_id=thread_id
                    )
                    
                    logger.log_test_end(test_name, "PASSED", duration)
                    break
                    
                except AssertionError as e:
                    # Test assertion failed
                    last_exception = e
                    if attempt == retry_count:
                        end_time = datetime.now()
                        duration = (end_time - start_time).total_seconds()
                        
                        result = TestResult(
                            test_name=test_name,
                            status="FAILED",
                            start_time=start_time,
                            end_time=end_time,
                            duration=duration,
                            error_message=str(e),
                            stack_trace=traceback.format_exc(),
                            thread_id=thread_id
                        )
                        
                        logger.log_test_end(test_name, "FAILED", duration)
                        logger.error(f"Test failed after {retry_count + 1} attempts: {str(e)}")
                    else:
                        logger.warning(f"Test attempt {attempt + 1} failed, retrying: {str(e)}")
                        time.sleep(1)  # Brief pause before retry
                
                except Exception as e:
                    # Unexpected error
                    last_exception = e
                    if attempt == retry_count:
                        end_time = datetime.now()
                        duration = (end_time - start_time).total_seconds()
                        
                        result = TestResult(
                            test_name=test_name,
                            status="ERROR",
                            start_time=start_time,
                            end_time=end_time,
                            duration=duration,
                            error_message=str(e),
                            stack_trace=traceback.format_exc(),
                            thread_id=thread_id
                        )
                        
                        logger.log_test_end(test_name, "ERROR", duration)
                        logger.error(f"Test error after {retry_count + 1} attempts: {str(e)}")
                    else:
                        logger.warning(f"Test attempt {attempt + 1} had error, retrying: {str(e)}")
                        time.sleep(1)  # Brief pause before retry
        
        except KeyboardInterrupt:
            # Handle interruption gracefully
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            result = TestResult(
                test_name=test_name,
                status="SKIPPED",
                start_time=start_time,
                end_time=end_time,
                duration=duration,
                error_message="Test execution interrupted",
                thread_id=thread_id
            )
            
            logger.log_test_end(test_name, "SKIPPED", duration)
        
        # Notify observers of test completion
        for observer in self._observers:
            observer.on_test_complete(result)
        
        return result
    
    def _log_execution_summary(self, results: List[TestResult]) -> None:
        """Log execution summary."""
        total_tests = len(results)
        passed_tests = len([r for r in results if r.status == "PASSED"])
        failed_tests = len([r for r in results if r.status == "FAILED"])
        error_tests = len([r for r in results if r.status == "ERROR"])
        skipped_tests = len([r for r in results if r.status == "SKIPPED"])
        
        total_duration = sum(r.duration for r in results)
        
        logger.info("=" * 50)
        logger.info("TEST EXECUTION SUMMARY")
        logger.info("=" * 50)
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {failed_tests}")
        logger.info(f"Errors: {error_tests}")
        logger.info(f"Skipped: {skipped_tests}")
        logger.info(f"Total Duration: {total_duration:.2f} seconds")
        logger.info("=" * 50)
        
        # Log failed/error tests details
        if failed_tests > 0 or error_tests > 0:
            logger.info("FAILED/ERROR TESTS:")
            for result in results:
                if result.status in ["FAILED", "ERROR"]:
                    logger.error(f"  {result.test_name}: {result.error_message}")
    
    def get_test_registry(self) -> Dict[str, Callable]:
        """Get registered tests."""
        return self._test_registry.copy()


class ConsoleTestObserver(TestExecutionObserver):
    """Console observer for test execution events."""
    
    def on_test_start(self, test_name: str, thread_id: int) -> None:
        """Called when a test starts execution."""
        logger.info(f"[Thread-{thread_id}] Starting test: {test_name}")
    
    def on_test_complete(self, result: TestResult) -> None:
        """Called when a test completes execution."""
        status_emoji = {
            "PASSED": "✅",
            "FAILED": "❌",
            "ERROR": "💥",
            "SKIPPED": "⏭️"
        }
        
        emoji = status_emoji.get(result.status, "❓")
        logger.info(f"[Thread-{result.thread_id}] {emoji} {result.test_name} - {result.status} ({result.duration:.2f}s)")
    
    def on_execution_start(self, total_tests: int) -> None:
        """Called when test execution starts."""
        logger.info(f"🚀 Starting execution of {total_tests} tests")
    
    def on_execution_complete(self, results: List[TestResult]) -> None:
        """Called when all tests complete execution."""
        passed = len([r for r in results if r.status == "PASSED"])
        total = len(results)
        logger.info(f"🏁 Test execution completed: {passed}/{total} tests passed")


# Singleton instance
test_executor = TestExecutor()
# Add default console observer
test_executor.add_observer(ConsoleTestObserver())
