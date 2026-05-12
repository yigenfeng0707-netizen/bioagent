"""
Test runner script for BioAgent
Automatically finds Python and runs pytest with coverage
"""

import os
import sys
import subprocess
import shutil

def find_python():
    """Find Python executable"""
    # Common Python locations on Windows
    possible_paths = [
        r'C:\Python312\python.exe',
        r'C:\Python311\python.exe',
        r'C:\Python310\python.exe',
        r'C:\Python39\python.exe',
        r'C:\Python38\python.exe',
        r'C:\Program Files\Python312\python.exe',
        r'C:\Program Files\Python311\python.exe',
        r'C:\Program Files (x86)\Python312\python.exe',
        r'C:\Users\{}\AppData\Local\Programs\Python\Python312\python.exe'.format(os.getenv('USERNAME', '')),
        r'C:\Users\{}\AppData\Local\Programs\Python\Python311\python.exe'.format(os.getenv('USERNAME', '')),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    # Try to find via where command
    try:
        result = subprocess.run(['where', 'python'], capture_output=True, text=True)
        if result.returncode == 0:
            python_path = result.stdout.strip().split('\n')[0]
            if os.path.exists(python_path):
                return python_path
    except:
        pass
    
    return None


def run_tests():
    """Run the test suite"""
    
    print("=" * 70)
    print("BioAgent Test Suite Runner")
    print("=" * 70)
    
    # Find Python
    python_exe = find_python()
    if not python_exe:
        print("\n❌ Python not found! Please install Python 3.8+")
        print("Download from: https://www.python.org/downloads/")
        sys.exit(1)
    
    print(f"\n✅ Found Python: {python_exe}")
    
    # Change to project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    print(f"📁 Project directory: {project_dir}")
    
    # Install dependencies if needed
    print("\n📦 Checking/installing dependencies...")
    install_cmd = [python_exe, '-m', 'pip', 'install', '-q', 
                   'pyyaml', 'numpy', 'pytest', 'pytest-cov']
    
    try:
        subprocess.run(install_cmd, check=True, capture_output=True)
        print("✅ Dependencies installed/verified")
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Warning: Some dependencies may not be installed: {e}")
    
    # Run tests with coverage
    print("\n" + "=" * 70)
    print("🧪 Running Test Suite...")
    print("=" * 70 + "\n")
    
    test_cmd = [
        python_exe, '-m', 'pytest',
        'tests/',
        '-v',
        '--tb=short',
        '--cov=src',
        '--cov-report=term-missing',
        '--cov-report=html:htmlcov',
        '--junitxml=test-results.xml'
    ]
    
    try:
        result = subprocess.run(test_cmd, cwd=project_dir)
        
        print("\n" + "=" * 70)
        if result.returncode == 0:
            print("✅ All tests passed!")
        else:
            print(f"❌ Some tests failed (exit code: {result.returncode})")
        print("=" * 70)
        
        # Show coverage report location
        if os.path.exists('htmlcov'):
            print(f"\n📊 Coverage report: {os.path.join(project_dir, 'htmlcov', 'index.html')}")
        
        return result.returncode
        
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        return 1


if __name__ == '__main__':
    exit_code = run_tests()
    sys.exit(exit_code)