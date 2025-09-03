"""
Logger implementation for the automation framework.
Following Single Responsibility Principle (SRP) - handles only logging operations.
"""

import logging
import os
import threading
from datetime import datetime
from typing import Optional
from src.core.interfaces import ILogger
from src.core.config_manager import config_manager


class AutomationLogger(ILogger):
    """Thread-safe logger implementation for automation framework."""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """Singleton pattern implementation."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._setup_logger()
    
    def _setup_logger(self) -> None:
        """Setup logger configuration."""
        self.logger = logging.getLogger('automation_framework')
        
        # Prevent adding multiple handlers
        if self.logger.handlers:
            return
        
        # Set log level
        log_level = config_manager.get_config('logging.level', 'INFO')
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Create formatters
        log_format = config_manager.get_config(
            'logging.format', 
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        formatter = logging.Formatter(log_format)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # File handler
        log_file_path = config_manager.get_config('logging.file_path', 'logs/automation.log')
        self._ensure_log_directory(log_file_path)
        
        file_handler = logging.FileHandler(log_file_path, encoding='utf-8')
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Thread-local storage for context
        self._thread_local = threading.local()
    
    def _ensure_log_directory(self, log_file_path: str) -> None:
        """Ensure log directory exists."""
        log_dir = os.path.dirname(log_file_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
    
    def _get_context_prefix(self) -> str:
        """Get thread-specific context prefix."""
        if not hasattr(self._thread_local, 'context'):
            thread_id = threading.current_thread().ident
            self._thread_local.context = f"[Thread-{thread_id}]"
        return self._thread_local.context
    
    def info(self, message: str) -> None:
        """Log info message."""
        self.logger.info(f"{self._get_context_prefix()} {message}")
    
    def error(self, message: str) -> None:
        """Log error message."""
        self.logger.error(f"{self._get_context_prefix()} {message}")
    
    def debug(self, message: str) -> None:
        """Log debug message."""
        self.logger.debug(f"{self._get_context_prefix()} {message}")
    
    def warning(self, message: str) -> None:
        """Log warning message."""
        self.logger.warning(f"{self._get_context_prefix()} {message}")
    
    def critical(self, message: str) -> None:
        """Log critical message."""
        self.logger.critical(f"{self._get_context_prefix()} {message}")
    
    def set_test_context(self, test_name: str) -> None:
        """Set test context for current thread."""
        thread_id = threading.current_thread().ident
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._thread_local.context = f"[Thread-{thread_id}][{test_name}][{timestamp}]"
    
    def log_test_start(self, test_name: str) -> None:
        """Log test start."""
        self.set_test_context(test_name)
        self.info(f"Starting test: {test_name}")
    
    def log_test_end(self, test_name: str, status: str, duration: float) -> None:
        """Log test completion."""
        self.info(f"Test {test_name} {status} in {duration:.2f} seconds")
    
    def log_step(self, step_description: str) -> None:
        """Log test step."""
        self.info(f"Step: {step_description}")
    
    def log_assertion(self, assertion_description: str, result: bool) -> None:
        """Log assertion result."""
        status = "PASSED" if result else "FAILED"
        log_method = self.info if result else self.error
        log_method(f"Assertion [{status}]: {assertion_description}")
    
    def log_exception(self, exception: Exception, context: str = "") -> None:
        """Log exception with context."""
        context_msg = f" - Context: {context}" if context else ""
        self.error(f"Exception occurred{context_msg}: {str(exception)}")


# Singleton instance
logger = AutomationLogger()
