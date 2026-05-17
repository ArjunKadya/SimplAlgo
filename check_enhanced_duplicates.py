#!/usr/bin/env python3
"""
Enhanced Files Duplicate Analysis
Comprehensive analysis of all enhanced files to identify potential duplicates
"""

import os
from pathlib import Path
from datetime import datetime
import re

def check_enhanced_duplicates():
    """Check all enhanced files for potential non-enhanced duplicates"""
    
    print('🔍 COMPREHENSIVE ENHANCED FILES DUPLICATE ANALYSIS')
    print('=' * 70)
    print(f'Analysis Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print()

    # Get all enhanced files
    enhanced_files = []
    
    # Python files
    for pattern in ['**/enhanced_*.py', '**/enhanced_*.ts']:
        for file_path in Path('.').rglob(pattern[3:]):  # Remove **/ prefix
            if 'legacy_backup' not in str(file_path):  # Skip legacy files
                enhanced_files.append(file_path)
    
    # Remove duplicates and sort
    enhanced_files = sorted(set(enhanced_files))
    
    print(f"📊 FOUND {len(enhanced_files)} ENHANCED FILES:")
    for i, file_path in enumerate(enhanced_files, 1):
        size_kb = file_path.stat().st_size / 1024
        print(f"  {i:2}. {file_path} ({size_kb:.1f} KB)")
    
    print("\n" + "="*70)
    print("🔍 CHECKING FOR POTENTIAL DUPLICATES:")
    print("="*70)
    
    duplicates_found = []
    
    for enhanced_file in enhanced_files:
        # Generate potential duplicate names
        file_name = enhanced_file.name
        file_dir = enhanced_file.parent
        
        # Remove 'enhanced_' prefix to find base name
        if file_name.startswith('enhanced_'):
            base_name = file_name[9:]  # Remove 'enhanced_' prefix
            potential_duplicate = file_dir / base_name
            
            if potential_duplicate.exists():
                duplicates_found.append((enhanced_file, potential_duplicate))
    
    if duplicates_found:
        print(f"\n⚠️  FOUND {len(duplicates_found)} POTENTIAL DUPLICATES:")
        for i, (enhanced, basic) in enumerate(duplicates_found, 1):
            print(f"\n{i}. DUPLICATE PAIR DETECTED:")
            print(f"   📄 Enhanced: {enhanced}")
            print(f"   📄 Basic:    {basic}")
            
            # File size comparison
            enhanced_size = enhanced.stat().st_size / 1024
            basic_size = basic.stat().st_size / 1024
            print(f"   📊 Sizes: Enhanced={enhanced_size:.1f}KB, Basic={basic_size:.1f}KB")
            
            # Read contents for comparison
            try:
                with open(enhanced, 'r', encoding='utf-8') as f:
                    enhanced_content = f.read()
                with open(basic, 'r', encoding='utf-8') as f:
                    basic_content = f.read()
                
                # Count lines
                enhanced_lines = len(enhanced_content.splitlines())
                basic_lines = len(basic_content.splitlines())
                print(f"   📝 Lines: Enhanced={enhanced_lines}, Basic={basic_lines}")
                
                # Quick feature comparison
                features_to_check = [
                    'async def', 'await ', 'typing.', 'Optional', 'Dict', 'List',
                    'logger', 'logging', 'try:', 'except:', 'finally:',
                    'class.*Enum', '@dataclass', 'error.*recovery', 'notification'
                ]
                
                enhanced_features = 0
                basic_features = 0
                
                for feature in features_to_check:
                    if re.search(feature, enhanced_content, re.IGNORECASE):
                        enhanced_features += 1
                    if re.search(feature, basic_content, re.IGNORECASE):
                        basic_features += 1
                
                print(f"   🏆 Features: Enhanced={enhanced_features}/{len(features_to_check)}, Basic={basic_features}/{len(features_to_check)}")
                
                # Recommendation
                if enhanced_size > basic_size * 1.5 and enhanced_features > basic_features:
                    print(f"   ✅ RECOMMENDATION: Keep enhanced version, remove basic")
                elif enhanced_features > basic_features:
                    print(f"   ✅ RECOMMENDATION: Enhanced has more features, consider removal of basic")
                else:
                    print(f"   🤔 RECOMMENDATION: Manual review required")
                    
            except Exception as e:
                print(f"   ❌ Error analyzing files: {e}")
    else:
        print("✅ NO DUPLICATE ENHANCED FILES FOUND!")
        print("   All enhanced files appear to be unique implementations.")
    
    print(f"\n{'='*70}")
    print("📋 NEXT STEPS:")
    if duplicates_found:
        print("1. Review each duplicate pair manually")
        print("2. Verify enhanced versions have superior functionality")
        print("3. Update imports to use enhanced versions")
        print("4. Safely remove basic duplicates")
        print("5. Test system functionality")
    else:
        print("✅ No action needed - all enhanced files are unique!")
    
    print(f"\n🎯 ANALYSIS COMPLETE - {len(duplicates_found)} duplicates identified")
    
    return duplicates_found

if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    duplicates = check_enhanced_duplicates()
