#!/usr/bin/env python3
"""
Verification script to check Python 3.9 compatibility and dependencies.
"""
import sys
from pathlib import Path


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ ERROR: Python 3.9 or higher is required!")
        return False
    else:
        print("✅ Python version is compatible")
        return True


def check_dependencies():
    """Check if required dependencies are installed."""
    dependencies = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'openpyxl': 'openpyxl',
        'yaml': 'pyyaml'
    }
    
    missing = []
    for module_name, package_name in dependencies.items():
        try:
            __import__(module_name)
            print(f"✅ {package_name} is installed")
        except ImportError:
            print(f"❌ {package_name} is NOT installed")
            missing.append(package_name)
    
    if missing:
        print(f"\n⚠️  Missing dependencies: {', '.join(missing)}")
        print("Install them with: python3 -m pip install -r requirements.txt")
        return False
    
    return True


def check_project_structure():
    """Check if project structure is correct."""
    required_dirs = [
        'agents',
        'data/input',
        'data/output',
        'logs'
    ]
    
    required_files = [
        'agents/__init__.py',
        'agents/base_agent.py',
        'agents/analysis_agent.py',
        'agents/developer_agent.py',
        'agents/testing_agent.py',
        'agents/verification_agent.py',
        'agents/data_handler.py',
        'orchestrator.py',
        'main.py',
        'config.yaml'
    ]
    
    missing_dirs = []
    missing_files = []
    
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            missing_dirs.append(dir_path)
    
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_dirs:
        print(f"⚠️  Missing directories: {', '.join(missing_dirs)}")
        print("Creating missing directories...")
        for dir_path in missing_dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        print("✅ Directories created")
    
    if missing_files:
        print(f"❌ Missing files: {', '.join(missing_files)}")
        return False
    
    print("✅ Project structure is correct")
    return True


def main():
    """Run all checks."""
    print("=" * 60)
    print("Data Product Builder - Setup Verification")
    print("=" * 60)
    print()
    
    print("1. Checking Python version...")
    py_ok = check_python_version()
    print()
    
    print("2. Checking dependencies...")
    deps_ok = check_dependencies()
    print()
    
    print("3. Checking project structure...")
    structure_ok = check_project_structure()
    print()
    
    print("=" * 60)
    if py_ok and deps_ok and structure_ok:
        print("✅ All checks passed! You're ready to use the system.")
        print()
        print("Try running:")
        print("  python3 example_usage.py")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
    print("=" * 60)


if __name__ == '__main__':
    main()


