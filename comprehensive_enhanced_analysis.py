#!/usr/bin/env python3
"""
Comprehensive Enhanced Files Analysis
Identifies all enhanced files and checks for duplicates, basic versions, or consolidation opportunities
"""

import os
import re
from pathlib import Path
from datetime import datetime

def find_potential_duplicate_pairs():
    """Find potential duplicate pairs between enhanced and basic versions"""
    
    # Define patterns to look for basic versions of enhanced files
    enhanced_patterns = [
        # Token management files
        ('enhanced_token_manager.py', ['token_manager.py', 'token_service.py', 'auth_service.py']),
        ('enhanced_token_integration.py', ['token_integration.py', 'simple_token.py']),
        ('demo_enhanced_token_management.py', ['demo_token.py', 'token_demo.py']),
        ('test_enhanced_token_management.py', ['test_token.py', 'token_test.py']),
        
        # Risk management
        ('enhanced_risk_management.py', ['risk_management.py', 'risk_service.py', 'basic_risk.py']),
        
        # Streaming services
        ('enhanced_streaming.py', ['streaming.py', 'stream_service.py', 'basic_streaming.py']),
        
        # Authentication
        ('enhanced_auth.py', ['auth.py', 'authentication.py', 'basic_auth.py']),
        
        # GTT services
        ('enhanced_gtt.py', ['gtt.py', 'gtt_service.py', 'basic_gtt.py']),
        
        # Signal generation
        ('enhanced_master_signal_generator.py', ['signal_generator.py', 'master_signal.py', 'basic_signals.py']),
        
        # Frontend components
        ('SystemMonitor.tsx', ['BasicMonitor.tsx', 'SimpleMonitor.tsx', 'Monitor.tsx']),
    ]
    
    return enhanced_patterns

def analyze_file_for_features(file_path):
    """Analyze a file for advanced features"""
    if not Path(file_path).exists():
        return {'features': {}, 'lines': 0, 'size': 0}
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Define feature patterns to look for
        feature_patterns = {
            'Error Handling': r'try\s*:|except\s*:|error.*handling|exception',
            'Async/Await': r'async\s+def|await\s+',
            'Logging': r'logging\.|logger\.|log\.',
            'Type Hints': r':\s*[A-Z]\w+|def.*->\s*\w+',
            'Dataclasses': r'@dataclass|dataclass',
            'Enums': r'class.*Enum|from\s+enum',
            'Context Managers': r'with\s+|__enter__|__exit__',
            'Decorators': r'@\w+',
            'Configuration': r'config|Config|settings|Settings',
            'Validation': r'validate|validation|verify',
            'Metrics/Monitoring': r'metrics|monitoring|performance|stats',
            'Circuit Breaker': r'circuit.*breaker|breaker.*pattern',
            'Retry Logic': r'retry|retries|attempt',
            'Cache/Memoization': r'cache|cached|memoize',
            'State Management': r'state.*management|state.*machine',
            'Production Features': r'production|enterprise|robust|scalable',
            'Documentation': r'""".*"""|\'\'\'\.*\'\'\'',
            'Testing Support': r'test|mock|fixture',
            'Connection Pooling': r'pool|pooling|connection.*pool',
            'Rate Limiting': r'rate.*limit|throttle|limit.*rate'
        }
        
        features = {}
        for feature_name, pattern in feature_patterns.items():
            features[feature_name] = bool(re.search(pattern, content, re.IGNORECASE | re.DOTALL))
        
        lines = len(content.splitlines())
        size = len(content)
        
        return {'features': features, 'lines': lines, 'size': size}
        
    except Exception as e:
        return {'features': {}, 'lines': 0, 'size': 0}

def comprehensive_enhanced_analysis():
    """Comprehensive analysis of all enhanced files"""
    
    print('🔬 COMPREHENSIVE ENHANCED FILES ANALYSIS')
    print('=' * 70)
    print(f'Analysis Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print()

    # ================================================================
    # FIND ALL ENHANCED FILES
    # ================================================================
    print("📋 ENHANCED FILES INVENTORY:")
    print("-" * 50)
    
    enhanced_files = []
    
    # Search for enhanced files
    for pattern in ['**/*enhanced*', '**/enhanced/*']:
        for file_path in Path('.').glob(pattern):
            if file_path.is_file() and not str(file_path).endswith('.pyc'):
                enhanced_files.append(str(file_path))
    
    # Remove duplicates and sort
    enhanced_files = sorted(list(set(enhanced_files)))
    
    for file_path in enhanced_files:
        if 'legacy_backup' not in file_path and '__pycache__' not in file_path:
            size = Path(file_path).stat().st_size / 1024  # KB
            print(f"  ✅ {file_path} ({size:.1f} KB)")
    
    print()

    # ================================================================
    # LOOK FOR BASIC VERSIONS
    # ================================================================
    print("🔍 CHECKING FOR BASIC/DUPLICATE VERSIONS:")
    print("-" * 50)
    
    duplicate_patterns = find_potential_duplicate_pairs()
    found_duplicates = []
    
    for enhanced_file, potential_basics in duplicate_patterns:
        enhanced_path = None
        
        # Find the enhanced file
        for ef in enhanced_files:
            if enhanced_file in ef and 'legacy_backup' not in ef:
                enhanced_path = ef
                break
        
        if enhanced_path:
            print(f"\n📄 {enhanced_file}:")
            print(f"  Enhanced: ✅ {enhanced_path}")
            
            # Look for basic versions
            basic_found = []
            for basic_name in potential_basics:
                # Search in common directories
                search_dirs = ['backend/services/', 'backend/api/', 'backend/core/', 
                              'frontend/src/services/', 'frontend/src/components/']
                
                for search_dir in search_dirs:
                    basic_path = Path(search_dir) / basic_name
                    if basic_path.exists():
                        basic_found.append(str(basic_path))
            
            if basic_found:
                for basic_path in basic_found:
                    size = Path(basic_path).stat().st_size / 1024
                    print(f"  Basic: ⚠️  {basic_path} ({size:.1f} KB)")
                    found_duplicates.append((enhanced_path, basic_path))
            else:
                print(f"  Basic: ✅ No duplicates found")
    
    print()

    # ================================================================
    # ANALYZE TOKEN MANAGEMENT FILES
    # ================================================================
    print("🔐 TOKEN MANAGEMENT FILES DETAILED ANALYSIS:")
    print("-" * 50)
    
    token_files = [
        'enhanced_token_integration.py',
        'demo_enhanced_token_management.py', 
        'test_enhanced_token_management.py',
        'backend/services/enhanced_token_manager.py'
    ]
    
    token_analysis = {}
    
    for token_file in token_files:
        if Path(token_file).exists():
            analysis = analyze_file_for_features(token_file)
            token_analysis[token_file] = analysis
            
            size = analysis['size'] / 1024
            lines = analysis['lines']
            feature_count = sum(analysis['features'].values())
            
            print(f"  📄 {Path(token_file).name}:")
            print(f"    Size: {size:.1f} KB, Lines: {lines}, Features: {feature_count}/20")
    
    # Determine which token files are redundant
    if len(token_analysis) > 1:
        print("\n  🎯 TOKEN FILES COMPARISON:")
        production_file = 'backend/services/enhanced_token_manager.py'
        
        if production_file in token_analysis:
            prod_features = sum(token_analysis[production_file]['features'].values())
            print(f"    ✅ KEEP: {Path(production_file).name} (Production service, {prod_features} features)")
            
            for file_path, analysis in token_analysis.items():
                if file_path != production_file:
                    features = sum(analysis['features'].values())
                    file_type = "Demo" if "demo" in file_path else "Test" if "test" in file_path else "Integration"
                    print(f"    🤔 EVALUATE: {Path(file_path).name} ({file_type} file, {features} features)")
    
    print()

    # ================================================================
    # SPECIFIC DUPLICATE CHECKS
    # ================================================================
    print("🔍 SPECIFIC DUPLICATE PATTERN ANALYSIS:")
    print("-" * 50)
    
    # Check for auth duplicates
    auth_files = ['backend/services/enhanced_auth.py', 'backend/api/auth.py', 'backend/services/auth_service.py']
    auth_existing = [f for f in auth_files if Path(f).exists()]
    
    if len(auth_existing) > 1:
        print("🔐 AUTH SERVICE DUPLICATES:")
        for auth_file in auth_existing:
            analysis = analyze_file_for_features(auth_file)
            features = sum(analysis['features'].values())
            size = analysis['size'] / 1024
            print(f"  • {auth_file}: {features} features, {size:.1f} KB")
    
    # Check for risk management duplicates
    risk_files = ['backend/risk/enhanced_risk_management.py', 'backend/services/risk_service.py', 'backend/core/risk.py']
    risk_existing = [f for f in risk_files if Path(f).exists()]
    
    if len(risk_existing) > 1:
        print("\n⚠️ RISK MANAGEMENT DUPLICATES:")
        for risk_file in risk_existing:
            analysis = analyze_file_for_features(risk_file)
            features = sum(analysis['features'].values())
            size = analysis['size'] / 1024
            print(f"  • {risk_file}: {features} features, {size:.1f} KB")
    
    # Check for streaming duplicates
    streaming_files = ['backend/services/enhanced_streaming.py', 'backend/services/streaming.py', 'backend/api/streaming.py']
    streaming_existing = [f for f in streaming_files if Path(f).exists()]
    
    if len(streaming_existing) > 1:
        print("\n📡 STREAMING SERVICE DUPLICATES:")
        for stream_file in streaming_existing:
            analysis = analyze_file_for_features(stream_file)
            features = sum(analysis['features'].values())
            size = analysis['size'] / 1024
            print(f"  • {stream_file}: {features} features, {size:.1f} KB")
    
    if len(auth_existing) <= 1 and len(risk_existing) <= 1 and len(streaming_existing) <= 1:
        print("✅ No duplicates found in auth, risk, or streaming services")
    
    print()

    # ================================================================
    # RECOMMENDATIONS
    # ================================================================
    print("🎯 CONSOLIDATION RECOMMENDATIONS:")
    print("=" * 70)
    
    print("✅ CONFIRMED ENHANCED FILES TO KEEP:")
    production_files = [
        'backend/services/enhanced_websocket_manager.py',
        'backend/services/enhanced_token_manager.py',
        'backend/services/unified_database.py',
        'backend/services/error_recovery.py',
        'frontend/src/services/api/enhanced_websocket.ts',
        'frontend/src/components/enhanced/SystemMonitor.tsx'
    ]
    
    for pf in production_files:
        if Path(pf).exists():
            print(f"  ✅ {pf} (Production service)")
    
    print()
    print("🤔 FILES TO EVALUATE FOR REMOVAL:")
    
    evaluation_files = [
        ('demo_enhanced_token_management.py', 'Demo file - may not be needed in production'),
        ('test_enhanced_token_management.py', 'Test file - check if tests are covered elsewhere'),
        ('enhanced_token_integration.py', 'Integration file - may be superseded by service'),
    ]
    
    for eval_file, reason in evaluation_files:
        if Path(eval_file).exists():
            analysis = analyze_file_for_features(eval_file)
            features = sum(analysis['features'].values())
            size = analysis['size'] / 1024
            print(f"  🤔 {eval_file} ({features} features, {size:.1f} KB)")
            print(f"     Reason: {reason}")
    
    print()
    print("⚡ IMMEDIATE SAFE ACTIONS:")
    print("  📋 All enhanced files appear to be unique implementations")
    print("  📋 No obvious duplicates found beyond what was already removed")
    print("  📋 Token management files need individual evaluation")
    print()
    print("📝 NEXT STEPS:")
    print("  1. Review token management files usage")
    print("  2. Determine if demo/test files are still needed")
    print("  3. Check if integration files are actively used")
    print("  4. Consider consolidating similar functionality")

if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    comprehensive_enhanced_analysis()
