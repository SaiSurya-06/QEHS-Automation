"""
Pytest-specific test runner script for the UI automation framework.
Provides convenient commands for running tests with pytest.
"""

import os
import sys
import subprocess
import argparse

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.core.config_manager import config_manager
from src.core.logger import logger


def run_pytest_command(args_list):
    """Run pytest with given arguments."""
    cmd = [sys.executable, "-m", "pytest"] + args_list
    logger.info(f"Executing: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, cwd=project_root)
        return result.returncode == 0
    except Exception as e:
        logger.error(f"Error running pytest: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Pytest Test Runner for UI Automation Framework")
    
    # Test selection
    parser.add_argument('--tests', '-t', default='tests/', help='Test path or specific test file')
    parser.add_argument('--markers', '-m', help='Run tests with specific markers (e.g., "smoke", "login")')
    parser.add_argument('--keywords', '-k', help='Run tests matching keyword expressions')
    
    # Execution options
    parser.add_argument('--parallel', '-p', action='store_true', help='Run tests in parallel')
    parser.add_argument('--workers', '-w', type=int, default=4, help='Number of parallel workers')
    parser.add_argument('--reruns', '-r', type=int, default=0, help='Number of reruns on failure')
    
    # Browser options
    parser.add_argument('--browser', '-b', default='chrome', help='Browser to use')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    
    # Reporting
    parser.add_argument('--html', action='store_true', help='Generate HTML report')
    parser.add_argument('--coverage', action='store_true', help='Generate coverage report')
    parser.add_argument('--allure', action='store_true', help='Generate Allure report')
    
    # Output control
    parser.add_argument('--verbose', '-v', action='count', default=1, help='Increase verbosity')
    parser.add_argument('--quiet', '-q', action='store_true', help='Reduce output')
    parser.add_argument('--tb', choices=['short', 'long', 'line', 'no'], default='short', help='Traceback format')
    
    # Development options
    parser.add_argument('--lf', '--last-failed', action='store_true', help='Run only last failed tests')
    parser.add_argument('--ff', '--failed-first', action='store_true', help='Run failed tests first')
    parser.add_argument('--pdb', action='store_true', help='Drop into debugger on failures')
    parser.add_argument('--maxfail', type=int, help='Stop after N failures')
    
    args = parser.parse_args()
    
    # Build pytest arguments
    pytest_args = [args.tests]
    
    # Verbosity
    if args.quiet:
        pytest_args.append('-q')
    else:
        pytest_args.extend(['-v'] * args.verbose)
    
    # Traceback format
    pytest_args.extend(['--tb', args.tb])
    
    # Test selection
    if args.markers:
        pytest_args.extend(['-m', args.markers])
    
    if args.keywords:
        pytest_args.extend(['-k', args.keywords])
    
    # Parallel execution
    if args.parallel:
        pytest_args.extend(['-n', str(args.workers)])
    
    # Reruns on failure
    if args.reruns > 0:
        pytest_args.extend(['--reruns', str(args.reruns)])
    
    # Browser options
    if args.browser:
        pytest_args.extend(['--browser', args.browser])
    
    if args.headless:
        pytest_args.append('--headless')
    
    # Reporting
    if args.html:
        pytest_args.extend(['--html', 'reports/pytest_report.html', '--self-contained-html'])
    
    if args.coverage:
        pytest_args.extend([
            '--cov=src',
            '--cov-report=html:reports/coverage',
            '--cov-report=term-missing'
        ])
    
    if args.allure:
        pytest_args.extend(['--alluredir', 'reports/allure-results'])
    
    # Development options
    if args.lf:
        pytest_args.append('--lf')
    
    if args.ff:
        pytest_args.append('--ff')
    
    if args.pdb:
        pytest_args.append('--pdb')
    
    if args.maxfail:
        pytest_args.extend(['--maxfail', str(args.maxfail)])
    
    # Create reports directory
    os.makedirs('reports', exist_ok=True)
    
    # Run pytest
    success = run_pytest_command(pytest_args)
    
    if success:
        print("\n✅ Tests completed successfully!")
    else:
        print("\n❌ Tests failed!")
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
