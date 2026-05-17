#!/usr/bin/env python3
"""
Detailed Duplicate Analysis and Safe Consolidation Plan
Analyzes the 3 found duplicates and provides safe consolidation steps
"""

import os
import re
from pathlib import Path
from datetime import datetime

def analyze_specific_duplicates():
    """Analyze the 3 specific duplicate pairs found"""
    
    print('🔬 DETAILED DUPLICATE ANALYSIS & CONSOLIDATION PLAN')
    print('=' * 70)
    print(f'Analysis Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print()

    duplicates = [
        {
            'enhanced': 'backend/api/enhanced_token_routes.py',
            'basic': 'backend/api/token_routes.py',
            'category': 'Token Routes'
        },
        {
            'enhanced': 'backend/quant/enhanced_master_signal_generator.py',
            'basic': 'backend/quant/master_signal_generator.py',
            'category': 'Signal Generator'
        },
        {
            'enhanced': 'backend/services/enhanced_token_manager.py',
            'basic': 'backend/services/token_manager.py',
            'category': 'Token Manager'
        }
    ]

    for i, duplicate in enumerate(duplicates, 1):
        print(f"📋 DUPLICATE PAIR {i}: {duplicate['category']}")
        print("=" * 50)
        
        enhanced_path = Path(duplicate['enhanced'])
        basic_path = Path(duplicate['basic'])
        
        # Check if files exist
        enhanced_exists = enhanced_path.exists()
        basic_exists = basic_path.exists()
        
        print(f"Enhanced: {enhanced_path}")
        print(f"  Status: {'✅ EXISTS' if enhanced_exists else '❌ MISSING'}")
        if enhanced_exists:
            enhanced_size = enhanced_path.stat().st_size / 1024
            print(f"  Size: {enhanced_size:.1f} KB")
        
        print(f"Basic: {basic_path}")
        print(f"  Status: {'✅ EXISTS' if basic_exists else '❌ MISSING'}")
        if basic_exists:
            basic_size = basic_path.stat().st_size / 1024
            print(f"  Size: {basic_size:.1f} KB")
        
        # Check usage in codebase
        print("🔍 Usage Analysis:")
        
        if duplicate['category'] == 'Token Routes':
            print("  📄 Checking token routes usage...")
            # Check if enhanced token routes are imported in main.py
            check_usage_in_main(duplicate)
        elif duplicate['category'] == 'Signal Generator':
            print("  📄 Checking signal generator usage...")
            check_signal_generator_usage(duplicate)
        elif duplicate['category'] == 'Token Manager':
            print("  📄 Checking token manager usage...")
            check_token_manager_usage(duplicate)
        
        print()

def check_usage_in_main(duplicate):
    """Check usage of token routes in main.py"""
    main_py = Path('backend/main.py')
    if main_py.exists():
        with open(main_py, 'r') as f:
            content = f.read()
        
        enhanced_import = 'enhanced_token_routes' in content
        basic_import = 'token_routes' in content and 'enhanced_token_routes' not in content
        
        if enhanced_import:
            print("    ✅ main.py imports enhanced token routes")
        elif basic_import:
            print("    ⚠️  main.py imports basic token routes")
        else:
            print("    ❓ No token routes import found in main.py")

def check_signal_generator_usage(duplicate):
    """Check usage of signal generators"""
    # Check for imports in backend files
    backend_files = list(Path('backend').rglob('*.py'))
    
    enhanced_refs = 0
    basic_refs = 0
    
    for file_path in backend_files:
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            
            if 'enhanced_master_signal_generator' in content:
                enhanced_refs += 1
            elif 'master_signal_generator' in content and 'enhanced_master_signal_generator' not in content:
                basic_refs += 1
        except:
            pass
    
    print(f"    Enhanced signal generator references: {enhanced_refs}")
    print(f"    Basic signal generator references: {basic_refs}")

def check_token_manager_usage(duplicate):
    """Check usage of token managers"""
    main_py = Path('backend/main.py')
    if main_py.exists():
        with open(main_py, 'r') as f:
            content = f.read()
        
        enhanced_import = 'enhanced_token_manager' in content
        basic_import = 'token_manager' in content and 'enhanced_token_manager' not in content
        
        if enhanced_import:
            print("    ✅ main.py imports enhanced token manager")
        elif basic_import:
            print("    ⚠️  main.py imports basic token manager")
        else:
            print("    ❓ No token manager import found in main.py")

def generate_consolidation_plan():
    """Generate step-by-step consolidation plan"""
    
    print("🎯 SAFE CONSOLIDATION PLAN")
    print("=" * 70)
    
    print("PRIORITY 1: Token Manager (Safe - Clear Winner)")
    print("-" * 50)
    print("✅ Action: Replace basic with enhanced token manager")
    print("📝 Steps:")
    print("  1. Update import in backend/main.py")
    print("  2. Remove backend/services/token_manager.py")
    print("  3. Verify no broken references")
    print()
    
    print("PRIORITY 2: Token Routes (Safe - Clear Winner)")
    print("-" * 50)
    print("✅ Action: Replace basic with enhanced token routes")
    print("📝 Steps:")
    print("  1. Check imports in backend/main.py")
    print("  2. Update to use enhanced version if needed")
    print("  3. Remove backend/api/token_routes.py")
    print()
    
    print("PRIORITY 3: Signal Generator (Requires Review)")
    print("-" * 50)
    print("🤔 Action: Manual review required")
    print("📝 Reason: Both files have similar feature counts")
    print("📝 Steps:")
    print("  1. Compare functionality in detail")
    print("  2. Check active usage in codebase")
    print("  3. Determine if enhanced version is truly better")
    print("  4. Make consolidation decision based on analysis")
    print()

if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    analyze_specific_duplicates()
    print()
    generate_consolidation_plan()
