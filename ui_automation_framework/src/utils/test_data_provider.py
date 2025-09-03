"""
Test data provider implementations.
Following Strategy Pattern for different data sources.
Single Responsibility Principle (SRP) - handles only test data provision.
"""

import json
import csv
import yaml
import os
from typing import Any, Dict, List
from abc import ABC, abstractmethod
from src.core.interfaces import ITestDataProvider
from src.core.logger import logger


class TestDataProvider(ITestDataProvider):
    """Main test data provider that delegates to specific implementations."""
    
    def __init__(self):
        self._providers: Dict[str, ITestDataProvider] = {
            'json': JsonTestDataProvider(),
            'csv': CsvTestDataProvider(),
            'yaml': YamlTestDataProvider(),
            'static': StaticTestDataProvider()
        }
    
    def get_test_data(self, test_name: str, source_type: str = 'static', **kwargs) -> Dict[str, Any]:
        """Get test data using specified provider."""
        # Handle special case for QEHS test data from JSON file
        if source_type.lower() == 'qehs':
            json_provider = self._providers.get('json')
            file_path = os.path.join("test_data", "qehs_test_data.json")
            return json_provider.get_test_data(test_name, file_path=file_path)
        
        provider = self._providers.get(source_type.lower())
        if not provider:
            raise ValueError(f"Unsupported data source type: {source_type}")
        
        return provider.get_test_data(test_name, **kwargs)
    
    def add_provider(self, name: str, provider: ITestDataProvider) -> None:
        """Add a new data provider (Open/Closed Principle)."""
        self._providers[name.lower()] = provider


class JsonTestDataProvider(ITestDataProvider):
    """Test data provider for JSON files."""
    
    def __init__(self, base_path: str = "test_data"):
        self.base_path = base_path
        self._cache: Dict[str, Dict[str, Any]] = {}
    
    def get_test_data(self, test_name: str, file_path: str = None, **kwargs) -> Dict[str, Any]:
        """Get test data from JSON file."""
        if file_path is None:
            file_path = os.path.join(self.base_path, f"{test_name}.json")
        
        if file_path in self._cache:
            return self._cache[file_path].get(test_name, {})
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                self._cache[file_path] = data
                logger.debug(f"Loaded test data from JSON: {file_path}")
                return data.get(test_name, data)
        except FileNotFoundError:
            logger.error(f"Test data file not found: {file_path}")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in test data file: {file_path} - {str(e)}")
            return {}


class CsvTestDataProvider(ITestDataProvider):
    """Test data provider for CSV files."""
    
    def __init__(self, base_path: str = "test_data"):
        self.base_path = base_path
        self._cache: Dict[str, List[Dict[str, Any]]] = {}
    
    def get_test_data(self, test_name: str, file_path: str = None, row_index: int = 0, **kwargs) -> Dict[str, Any]:
        """Get test data from CSV file."""
        if file_path is None:
            file_path = os.path.join(self.base_path, f"{test_name}.csv")
        
        if file_path not in self._cache:
            self._load_csv_data(file_path)
        
        data_rows = self._cache.get(file_path, [])
        if row_index < len(data_rows):
            return data_rows[row_index]
        
        logger.warning(f"Row index {row_index} not found in CSV file: {file_path}")
        return {}
    
    def _load_csv_data(self, file_path: str) -> None:
        """Load CSV data into cache."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                self._cache[file_path] = list(reader)
                logger.debug(f"Loaded test data from CSV: {file_path}")
        except FileNotFoundError:
            logger.error(f"Test data file not found: {file_path}")
            self._cache[file_path] = []
        except Exception as e:
            logger.error(f"Error reading CSV file: {file_path} - {str(e)}")
            self._cache[file_path] = []
    
    def get_all_test_data(self, test_name: str, file_path: str = None, **kwargs) -> List[Dict[str, Any]]:
        """Get all test data rows from CSV file."""
        if file_path is None:
            file_path = os.path.join(self.base_path, f"{test_name}.csv")
        
        if file_path not in self._cache:
            self._load_csv_data(file_path)
        
        return self._cache.get(file_path, [])


class YamlTestDataProvider(ITestDataProvider):
    """Test data provider for YAML files."""
    
    def __init__(self, base_path: str = "test_data"):
        self.base_path = base_path
        self._cache: Dict[str, Dict[str, Any]] = {}
    
    def get_test_data(self, test_name: str, file_path: str = None, **kwargs) -> Dict[str, Any]:
        """Get test data from YAML file."""
        if file_path is None:
            file_path = os.path.join(self.base_path, f"{test_name}.yaml")
        
        if file_path in self._cache:
            return self._cache[file_path].get(test_name, {})
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = yaml.safe_load(file)
                self._cache[file_path] = data
                logger.debug(f"Loaded test data from YAML: {file_path}")
                return data.get(test_name, data)
        except FileNotFoundError:
            logger.error(f"Test data file not found: {file_path}")
            return {}
        except yaml.YAMLError as e:
            logger.error(f"Invalid YAML in test data file: {file_path} - {str(e)}")
            return {}


class StaticTestDataProvider(ITestDataProvider):
    """Test data provider for static/hardcoded data."""
    
    def __init__(self):
        # Static test data for common test scenarios
        self._static_data = {
            'login_valid': {
                'username': 'standard_user',
                'password': 'secret_sauce'
            },
            'login_invalid': {
                'username': 'invalid_user',
                'password': 'invalid_password'
            },
            'login_locked_user': {
                'username': 'locked_out_user',
                'password': 'secret_sauce'
            },
            'login_problem_user': {
                'username': 'problem_user',
                'password': 'secret_sauce'
            },
            'login_performance_user': {
                'username': 'performance_glitch_user',
                'password': 'secret_sauce'
            },
            'login_empty_credentials': {
                'username': '',
                'password': ''
            },
            'login_empty_username': {
                'username': '',
                'password': 'secret_sauce'
            },
            'login_empty_password': {
                'username': 'standard_user',
                'password': ''
            },
            'test_urls': {
                'base_url': 'https://www.saucedemo.com',
                'login_url': 'https://www.saucedemo.com/',
                'inventory_url': 'https://www.saucedemo.com/inventory.html'
            },
            'expected_messages': {
                'login_error_invalid': 'Epic sadface: Username and password do not match any user in this service',
                'login_error_locked': 'Epic sadface: Sorry, this user has been locked out.',
                'login_error_empty_username': 'Epic sadface: Username is required',
                'login_error_empty_password': 'Epic sadface: Password is required'
            },
            'browser_configs': {
                'chrome_headless': {
                    'browser': 'chrome',
                    'headless': True,
                    'window_size': '1920,1080'
                },
                'firefox_headed': {
                    'browser': 'firefox',
                    'headless': False,
                    'window_size': '1366,768'
                }
            }
        }
    
    def get_test_data(self, test_name: str, **kwargs) -> Dict[str, Any]:
        """Get static test data."""
        data = self._static_data.get(test_name, {})
        logger.debug(f"Retrieved static test data for: {test_name}")
        return data
    
    def add_static_data(self, test_name: str, data: Dict[str, Any]) -> None:
        """Add new static test data."""
        self._static_data[test_name] = data
        logger.debug(f"Added static test data for: {test_name}")
    
    def get_all_static_data(self) -> Dict[str, Dict[str, Any]]:
        """Get all static test data."""
        return self._static_data.copy()


# Singleton instance
test_data_provider = TestDataProvider()
