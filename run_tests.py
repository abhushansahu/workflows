#!/usr/bin/env python3
"""
Test runner for the Workflow Orchestrator Framework.

This script runs all tests and provides coverage reporting.
"""

import sys
import subprocess
import os
from pathlib import Path

def run_tests():
    """Run all tests with coverage."""
    print("🧪 Running Workflow Orchestrator Framework Tests")
    print("=" * 60)
    
    # Add src to Python path
    src_path = Path(__file__).parent / "src"
    sys.path.insert(0, str(src_path))
    
    # Run pytest with coverage
    cmd = [
        "python", "-m", "pytest",
        "tests/",
        "-v",
        "--cov=src",
        "--cov-report=term-missing",
        "--cov-report=html",
        "--cov-report=xml"
    ]
    
    try:
        result = subprocess.run(cmd, check=True)
        print("\n✅ All tests passed!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Tests failed with exit code {e.returncode}")
        return False

def run_linting():
    """Run code linting checks."""
    print("\n🔍 Running Code Linting")
    print("-" * 40)
    
    # Run flake8
    flake8_cmd = ["python", "-m", "flake8", "src/", "tests/"]
    try:
        subprocess.run(flake8_cmd, check=True)
        print("✅ Flake8 passed")
    except subprocess.CalledProcessError:
        print("❌ Flake8 failed")
        return False
    
    # Run mypy
    mypy_cmd = ["python", "-m", "mypy", "src/"]
    try:
        subprocess.run(mypy_cmd, check=True)
        print("✅ MyPy passed")
    except subprocess.CalledProcessError:
        print("❌ MyPy failed")
        return False
    
    return True

def run_formatting():
    """Run code formatting checks."""
    print("\n🎨 Running Code Formatting")
    print("-" * 40)
    
    # Run black
    black_cmd = ["python", "-m", "black", "--check", "src/", "tests/"]
    try:
        subprocess.run(black_cmd, check=True)
        print("✅ Black formatting check passed")
    except subprocess.CalledProcessError:
        print("❌ Black formatting check failed")
        return False
    
    # Run isort
    isort_cmd = ["python", "-m", "isort", "--check-only", "src/", "tests/"]
    try:
        subprocess.run(isort_cmd, check=True)
        print("✅ isort import sorting check passed")
    except subprocess.CalledProcessError:
        print("❌ isort import sorting check failed")
        return False
    
    return True

def main():
    """Main test runner function."""
    print("🚀 Workflow Orchestrator Framework - Test Suite")
    print("=" * 60)
    
    # Run formatting checks
    formatting_ok = run_formatting()
    
    # Run linting checks
    linting_ok = run_linting()
    
    # Run tests
    tests_ok = run_tests()
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 60)
    print(f"Formatting: {'✅ PASS' if formatting_ok else '❌ FAIL'}")
    print(f"Linting:    {'✅ PASS' if linting_ok else '❌ FAIL'}")
    print(f"Tests:      {'✅ PASS' if tests_ok else '❌ FAIL'}")
    
    if formatting_ok and linting_ok and tests_ok:
        print("\n🎉 All checks passed!")
        return 0
    else:
        print("\n💥 Some checks failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 