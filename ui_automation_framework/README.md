# UI Automation Framework

A comprehensive, scalable UI automation framework built with Python and Selenium, following SOLID principles and implementing the Page Object Model pattern. The framework supports parallel test execution and provides extensive logging, reporting, and configuration management capabilities.

## 🏗️ Architecture Overview

### Core Components

1. **Core Layer (`src/core/`)**
   - `interfaces.py` - Abstract interfaces following Interface Segregation Principle
   - `base_page.py` - Base page object with common functionality
   - `base_test.py` - Base test class with setup/teardown and utilities
   - `driver_factory.py` - WebDriver factory with thread-safe driver management
   - `config_manager.py` - Configuration management with JSON/YAML support
   - `logger.py` - Thread-safe logging with context management
   - `test_executor.py` - Parallel test execution engine

2. **Page Objects (`src/pages/`)**
   - `login_page.py` - SauceDemo login page implementation
   - `inventory_page.py` - SauceDemo inventory page implementation

3. **Utilities (`src/utils/`)**
   - `test_data_provider.py` - Strategy pattern for test data management

4. **Tests (`tests/`)**
   - `test_login.py` - Comprehensive login test suite

### SOLID Principles Implementation

- **Single Responsibility Principle (SRP)**: Each class has a single, well-defined responsibility
- **Open/Closed Principle (OCP)**: Framework is open for extension, closed for modification
- **Liskov Substitution Principle (LSP)**: Derived classes can substitute base classes
- **Interface Segregation Principle (ISP)**: Interfaces are specific and focused
- **Dependency Inversion Principle (DIP)**: Depends on abstractions, not concretions

## 🚀 Features

### Parallel Execution
- Thread-safe WebDriver management
- Configurable thread pool size
- Thread-local storage for isolation
- Observer pattern for execution monitoring

### Configuration Management
- JSON/YAML configuration support
- Environment-specific configurations
- Runtime configuration updates
- Default fallback values

### Logging & Reporting
- Thread-safe logging with context
- Multiple log levels and formats
- Test execution summaries
- Screenshot capture on failures

### Test Data Management
- Multiple data source strategies (JSON, CSV, YAML, Static)
- Parameterized test support
- Test data caching
- Environment-specific test data

### Browser Support
- Chrome, Firefox, Edge support
- Headless execution mode
- Automatic WebDriver management
- Custom browser configurations

## 📦 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ui_automation_framework
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Verify installation:
```bash
python run_tests.py --help
```

## 🎯 Usage

### Running Tests with Pytest (Recommended)

#### Basic execution:
```bash
python run_pytest.py
```

#### Parallel execution:
```bash
python run_pytest.py --parallel --workers 4
```

#### Run specific test markers:
```bash
python run_pytest.py --markers "smoke"
python run_pytest.py --markers "login and not slow"
```

#### Run with keyword filtering:
```bash
python run_pytest.py --keywords "valid_credentials"
```

#### Generate reports:
```bash
python run_pytest.py --html --coverage --allure
```

#### Browser-specific execution:
```bash
python run_pytest.py --browser chrome --headless
```

#### Development options:
```bash
python run_pytest.py --lf --pdb  # Run last failed tests with debugger
python run_pytest.py --ff --maxfail 3  # Run failed first, stop after 3 failures
```

### Running Tests with Original Runner

#### Basic execution:
```bash
python run_tests.py --framework pytest
```

#### Parallel execution:
```bash
python run_tests.py --framework pytest --parallel --threads 4
```

#### Custom framework execution:
```bash
python run_tests.py --framework custom --parallel --threads 4
```

### Direct Pytest Commands

#### Run all tests:
```bash
pytest tests/ -v
```

#### Run with parallel execution:
```bash
pytest tests/ -v -n 4
```

#### Run specific markers:
```bash
pytest tests/ -v -m "smoke"
pytest tests/ -v -m "login and not slow"
```

#### Generate HTML report:
```bash
pytest tests/ -v --html=reports/report.html --self-contained-html
```

#### Run with coverage:
```bash
pytest tests/ -v --cov=src --cov-report=html
```

### Command Line Options

#### Pytest Runner (run_pytest.py):
- `--tests, -t`: Test path or specific test file
- `--markers, -m`: Run tests with specific markers
- `--keywords, -k`: Run tests matching keywords
- `--parallel, -p`: Run tests in parallel
- `--workers, -w`: Number of parallel workers
- `--browser, -b`: Browser type (chrome/firefox/edge)
- `--headless`: Run browser in headless mode
- `--html`: Generate HTML report
- `--coverage`: Generate coverage report
- `--allure`: Generate Allure report
- `--lf`: Run only last failed tests
- `--ff`: Run failed tests first
- `--pdb`: Drop into debugger on failures

#### Original Runner (run_tests.py):
- `--parallel, -p`: Run tests in parallel
- `--threads, -t`: Number of parallel threads (default: 4)
- `--filter, -f`: Filter tests by name (case insensitive)
- `--framework, -fw`: Test framework to use (unittest/custom/pytest)
- `--browser, -b`: Browser type (chrome/firefox/edge)
- `--headless`: Run browser in headless mode
- `--config, -c`: Path to configuration file

### 🏷️ Pytest Markers

The framework includes custom pytest markers for better test organization:

- `@pytest.mark.ui`: UI tests that require browser interaction
- `@pytest.mark.login`: Login functionality tests
- `@pytest.mark.saucedemo`: Tests specific to SauceDemo application
- `@pytest.mark.smoke`: Smoke tests for critical functionality
- `@pytest.mark.regression`: Regression test suite
- `@pytest.mark.slow`: Tests that take longer to execute
- `@pytest.mark.parallel`: Tests that can be run in parallel
- `@pytest.mark.sequential`: Tests that must be run sequentially

#### Using Markers:
```bash
# Run smoke tests only
pytest tests/ -m "smoke"

# Run login tests but exclude slow ones
pytest tests/ -m "login and not slow"

# Run UI tests in parallel
pytest tests/ -m "ui" -n 4

# Run regression suite
pytest tests/ -m "regression"
```

### Configuration

#### JSON Configuration (`config/config.json`):
```json
{
  "browser": {
    "default": "chrome",
    "headless": false,
    "window_size": "1920,1080"
  },
  "test_execution": {
    "parallel_threads": 4,
    "retry_count": 2,
    "screenshot_on_failure": true
  },
  "timeouts": {
    "explicit_wait": 10,
    "element_wait": 5,
    "page_load": 30
  }
}
```

## 🧪 Test Implementation

### Creating New Page Objects

```python
from src.core.base_page import BasePage
from selenium.webdriver.common.by import By

class MyPage(BasePage):
    # Locators
    ELEMENT_LOCATOR = (By.ID, "element-id")
    
    def __init__(self, driver):
        super().__init__(driver)
        self.url = "https://example.com/page"
    
    def is_page_loaded(self):
        return self.is_displayed(self.ELEMENT_LOCATOR)
    
    def perform_action(self):
        self.click(self.ELEMENT_LOCATOR)
        return self
```

### Creating New Tests

```python
from src.core.base_test import BaseTest

class MyTests(BaseTest):
    def test_example(self):
        # Test implementation
        self.navigate_to_login_page()
        self.perform_login()
        # Assertions...
```

### Adding Test Data

```python
# Static data in test_data_provider.py
test_data_provider.add_static_data('my_test', {
    'username': 'test_user',
    'password': 'test_pass'
})

# JSON file: test_data/my_test.json
{
  "my_test": {
    "username": "test_user",
    "password": "test_pass"
  }
}
```

## 📊 Reporting

### Test Execution Reports
- Console output with real-time progress
- Summary reports in `reports/` directory
- Screenshots on failure in `screenshots/failures/`
- Detailed logs in `logs/automation.log`

### Report Contents
- Test execution summary (passed/failed/errors)
- Individual test results with timing
- Error details and stack traces
- Success rate and total duration

## 🔧 Extensibility

### Adding New Browsers
```python
from src.core.driver_factory import driver_factory

def create_safari_driver(**kwargs):
    # Safari driver implementation
    pass

driver_factory.add_browser_support('safari', create_safari_driver)
```

### Adding New Data Providers
```python
from src.core.interfaces import ITestDataProvider

class DatabaseTestDataProvider(ITestDataProvider):
    def get_test_data(self, test_name, **kwargs):
        # Database implementation
        pass

test_data_provider.add_provider('database', DatabaseTestDataProvider())
```

### Adding Test Observers
```python
from src.core.test_executor import TestExecutionObserver

class CustomObserver(TestExecutionObserver):
    def on_test_complete(self, result):
        # Custom handling
        pass

test_executor.add_observer(CustomObserver())
```

## 🔒 Thread Safety

The framework implements comprehensive thread safety:

- **WebDriver Management**: Thread-local storage for driver instances
- **Logging**: Thread-safe logger with context isolation
- **Configuration**: Immutable configuration with thread-safe access
- **Test Data**: Cached data with concurrent access protection
- **Test Execution**: Parallel execution with proper resource isolation

## 🐛 Debugging

### Enable Debug Logging
```json
{
  "logging": {
    "level": "DEBUG"
  }
}
```

### Screenshots on Failure
```json
{
  "test_execution": {
    "screenshot_on_failure": true
  }
}
```

### Headless Debugging
```bash
python run_tests.py --browser chrome  # Run headed for debugging
```

## 📈 Performance Optimization

### Parallel Execution Tips
- Optimal thread count: 2-4 threads per CPU core
- Monitor resource usage during execution
- Use headless mode for better performance
- Implement proper test isolation

### Browser Optimization
```json
{
  "browser": {
    "headless": true,
    "window_size": "1920,1080"
  }
}
```

## 🤝 Contributing

1. Follow SOLID principles
2. Implement proper error handling
3. Add comprehensive logging
4. Write unit tests for new features
5. Update documentation

## 📝 License

This project is licensed under the MIT License.

## 🔗 Dependencies

- `selenium>=4.15.2` - WebDriver automation
- `webdriver-manager>=4.0.1` - Automatic driver management
- `pytest>=7.4.3` - Testing framework
- `PyYAML>=6.0.1` - YAML configuration support
- `concurrent-futures>=3.1.1` - Parallel execution

## 📞 Support

For issues and questions:
1. Check the logs in `logs/automation.log`
2. Review test reports in `reports/` directory
3. Check screenshots in `screenshots/failures/` for visual debugging
4. Enable debug logging for detailed troubleshooting
