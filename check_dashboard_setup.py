#!/usr/bin/env python3
"""
Diagnostic script to check if the dashboard can find all required modules.
Run this before starting the dashboard to verify everything is set up correctly.
"""

import sys
import os
from pathlib import Path

def check_setup():
    print("=" * 60)
    print("OpenStack Intelligence Dashboard - Setup Check")
    print("=" * 60)
    print()
    
    # Check current directory
    cwd = Path.cwd()
    print(f"📁 Current directory: {cwd}")
    print()
    
    # Check for required files
    print("📋 Checking for required files:")
    required_files = [
        'version_inventory.py',
        'openstack_repo_scanner.py',
        'openstack_compatibility.py',
        'openstack_github_version_resolver.py',
        'dashboard/app.py',
    ]
    
    all_files_present = True
    for file in required_files:
        file_path = cwd / file
        exists = file_path.exists()
        status = "✅" if exists else "❌"
        print(f"  {status} {file}")
        if not exists:
            all_files_present = False
    print()
    
    if not all_files_present:
        print("❌ ERROR: Some required files are missing!")
        print("   Make sure you're running this from the project root directory.")
        print(f"   Expected location: /home/dzoan/GIT-Dash-IntAIL")
        return False
    
    # Simulate the path setup that app.py does
    print("🔧 Setting up Python path (as app.py does)...")
    app_file = cwd / 'dashboard' / 'app.py'
    sys.path.insert(0, str(app_file.parent.parent))
    sys.path.insert(0, str(app_file.parent))
    print(f"  Added to path: {app_file.parent.parent}")
    print(f"  Added to path: {app_file.parent}")
    print()
    
    # Test imports
    print("🔍 Testing imports:")
    imports_successful = True
    
    # Test version_inventory
    try:
        from version_inventory import VersionInventory
        print("  ✅ version_inventory.VersionInventory")
        # Try to instantiate
        scanner = VersionInventory(repo_path=str(cwd))
        print("     ✅ Can instantiate VersionInventory")
    except Exception as e:
        print(f"  ❌ version_inventory: {e}")
        imports_successful = False
    
    # Test openstack_repo_scanner
    try:
        from openstack_repo_scanner import OpenStackRepoScanner
        print("  ✅ openstack_repo_scanner.OpenStackRepoScanner")
        # Try to instantiate
        scanner = OpenStackRepoScanner(repo_path=str(cwd))
        print("     ✅ Can instantiate OpenStackRepoScanner")
    except Exception as e:
        print(f"  ❌ openstack_repo_scanner: {e}")
        imports_successful = False
    
    # Test openstack_compatibility
    try:
        from openstack_compatibility import OpenStackCompatibilityAnalyzer
        print("  ✅ openstack_compatibility.OpenStackCompatibilityAnalyzer")
    except Exception as e:
        print(f"  ❌ openstack_compatibility: {e}")
        imports_successful = False
    
    # Test openstack_github_version_resolver
    try:
        from openstack_github_version_resolver import OpenStackGitHubVersionResolver
        print("  ✅ openstack_github_version_resolver.OpenStackGitHubVersionResolver")
    except Exception as e:
        print(f"  ❌ openstack_github_version_resolver: {e}")
        imports_successful = False
    
    print()
    
    # Check Python packages
    print("📦 Checking Python dependencies:")
    required_packages = [
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'),
        ('matplotlib', 'matplotlib'),
        ('seaborn', 'seaborn'),
        ('plotly', 'plotly'),
        ('requests', 'requests'),
        ('yaml', 'pyyaml'),  # yaml module is from pyyaml package
    ]
    
    packages_ok = True
    for module_name, package_name in required_packages:
        try:
            __import__(module_name)
            print(f"  ✅ {package_name}")
        except ImportError:
            print(f"  ❌ {package_name} (not installed)")
            packages_ok = False
    
    print()
    print("=" * 60)
    
    if all_files_present and imports_successful and packages_ok:
        print("✅ ALL CHECKS PASSED!")
        print()
        print("You can now start the dashboard with:")
        print("  ./start_dashboard.sh")
        print()
        print("Or manually with:")
        print("  cd /home/dzoan/GIT-Dash-IntAIL")
        print("  streamlit run dashboard/app.py")
        return True
    else:
        print("❌ SOME CHECKS FAILED!")
        print()
        if not all_files_present:
            print("- Make sure you're in the correct directory")
        if not imports_successful:
            print("- Check that all Python files are present and have no syntax errors")
        if not packages_ok:
            print("- Install missing packages with: pip install -r requirements.txt")
        return False

if __name__ == "__main__":
    success = check_setup()
    sys.exit(0 if success else 1)
