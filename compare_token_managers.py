#!/usr/bin/env python3
"""
Token Manager Comparison and Migration Script
Compares basic vs enhanced token managers and safely migrates to the enhanced version
"""

import os
from pathlib import Path
from datetime import datetime

def compare_token_managers():
    """Compare basic vs enhanced token managers"""
    
    print('🔐 TOKEN MANAGER DETAILED COMPARISON')
    print('=' * 60)
    print(f'Analysis Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print()

    # Read both files for comparison
    basic_path = 'backend/services/token_manager.py'
    enhanced_path = 'backend/services/enhanced_token_manager.py'
    
    print("📊 FILE SIZE COMPARISON:")
    if Path(basic_path).exists():
        basic_size = Path(basic_path).stat().st_size / 1024
        with open(basic_path, 'r', encoding='utf-8') as f:
            basic_lines = len(f.readlines())
        print(f"  📄 Basic: {basic_size:.1f} KB, {basic_lines} lines")
    else:
        print("  ❌ Basic token_manager.py not found")
        return
    
    if Path(enhanced_path).exists():
        enhanced_size = Path(enhanced_path).stat().st_size / 1024
        with open(enhanced_path, 'r', encoding='utf-8') as f:
            enhanced_lines = len(f.readlines())
        print(f"  📄 Enhanced: {enhanced_size:.1f} KB, {enhanced_lines} lines")
    else:
        print("  ❌ Enhanced token_manager.py not found")
        return
    
    print()
    
    # Feature comparison
    print("🔍 FEATURE COMPARISON:")
    
    with open(basic_path, 'r', encoding='utf-8') as f:
        basic_content = f.read()
    
    with open(enhanced_path, 'r', encoding='utf-8') as f:
        enhanced_content = f.read()
    
    features = {
        'Basic Token Validation': 'check_token_validity',
        'Token Expiry Handling': 'handle_token_expiry|token.*expiry',
        'Notification System': 'notification|notify',
        'Error Recovery': 'error.*recovery|retry',
        'Status Monitoring': 'status.*monitor|monitoring',
        'Configuration Management': 'config|configuration',
        'Logging Support': 'logger|logging',
        'Async/Await Support': 'async def|await ',
        'Type Hints': ': Optional|: Dict|: List',
        'Enum Classes': 'class.*Enum',
        'Dataclass Support': '@dataclass',
        'Advanced Scheduling': 'schedule|interval',
        'Multiple Notification Channels': 'NotificationChannel|EMAIL|SMS',
        'Token Status Tracking': 'TokenStatus|VALID|EXPIRED',
        'Comprehensive Error Handling': 'try.*except.*finally|Exception',
        'Production-Grade Features': 'production|enterprise',
        'Health Monitoring': 'health.*check|health.*monitor',
        'Statistics Tracking': 'statistics|metrics',
        'Backup/Recovery': 'backup|recovery',
        'Auto-Reset Capabilities': 'auto.*reset|automatic'
    }
    
    basic_score = 0
    enhanced_score = 0
    
    print(f"{'Feature':<35} {'Basic':<8} {'Enhanced':<10}")
    print("-" * 55)
    
    for feature_name, pattern in features.items():
        import re
        basic_has = bool(re.search(pattern, basic_content, re.IGNORECASE))
        enhanced_has = bool(re.search(pattern, enhanced_content, re.IGNORECASE))
        
        if basic_has:
            basic_score += 1
        if enhanced_has:
            enhanced_score += 1
        
        basic_symbol = "✅" if basic_has else "❌"
        enhanced_symbol = "✅" if enhanced_has else "❌"
        
        print(f"{feature_name:<35} {basic_symbol:<8} {enhanced_symbol:<10}")
    
    print()
    print("📈 FEATURE SCORES:")
    total_features = len(features)
    basic_percentage = (basic_score / total_features) * 100
    enhanced_percentage = (enhanced_score / total_features) * 100
    
    print(f"  📄 Basic: {basic_score}/{total_features} features ({basic_percentage:.1f}%)")
    print(f"  📄 Enhanced: {enhanced_score}/{total_features} features ({enhanced_percentage:.1f}%)")
    
    if enhanced_score > basic_score:
        advantage = enhanced_score - basic_score
        print(f"  🏆 WINNER: Enhanced (+{advantage} features)")
    else:
        print(f"  🤔 Similar feature sets")
    
    print()
    
    # Check current usage
    print("🔗 CURRENT USAGE ANALYSIS:")
    main_py_path = 'backend/main.py'
    if Path(main_py_path).exists():
        with open(main_py_path, 'r', encoding='utf-8') as f:
            main_content = f.read()
        
        if 'from backend.services.token_manager import' in main_content:
            print("  ⚠️  main.py currently imports basic token_manager")
        elif 'from backend.services.enhanced_token_manager import' in main_content:
            print("  ✅ main.py already uses enhanced token_manager")
        else:
            print("  ❓ No token_manager import found in main.py")
    
    print()
    
    # Recommendations
    print("🎯 MIGRATION RECOMMENDATIONS:")
    if enhanced_score > basic_score:
        print("✅ RECOMMENDED ACTION: Migrate to enhanced token manager")
        print("  📋 Steps:")
        print("    1. Update main.py import")
        print("    2. Update function call to use enhanced version")
        print("    3. Remove basic token_manager.py")
        print("    4. Test enhanced functionality")
        
        print()
        print("🔧 SPECIFIC CHANGES NEEDED:")
        print("  📝 In main.py:")
        print("    FROM: from backend.services.token_manager import get_token_manager")
        print("    TO:   from backend.services.enhanced_token_manager import get_enhanced_token_manager")
        print()
        print("    FROM: token_manager = await get_token_manager()")
        print("    TO:   token_manager = await get_enhanced_token_manager()")
    else:
        print("🤔 Both files have similar features - manual review recommended")
    
    return enhanced_score > basic_score

if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    should_migrate = compare_token_managers()
    
    if should_migrate:
        print()
        print("⚡ Ready to perform safe migration to enhanced token manager!")
    else:
        print()
        print("📋 Manual review required before migration.")
