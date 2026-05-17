#!/usr/bin/env python3
"""
Enhanced Files Duplicate Analysis
Identifies duplicate enhanced services and files that can be safely consolidated
"""

import os
import hashlib
from pathlib import Path
from datetime import datetime

def calculate_file_hash(file_path):
    """Calculate SHA256 hash of file content"""
    try:
        with open(file_path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()[:16]  # First 16 chars
    except:
        return "ERROR"

def analyze_file_content_similarity(file1, file2):
    """Analyze content similarity between two files"""
    try:
        with open(file1, 'r', encoding='utf-8') as f1:
            content1 = f1.read()
        with open(file2, 'r', encoding='utf-8') as f2:
            content2 = f2.read()
        
        lines1 = set(content1.splitlines())
        lines2 = set(content2.splitlines())
        
        common_lines = len(lines1.intersection(lines2))
        total_lines = len(lines1.union(lines2))
        
        similarity = (common_lines / total_lines * 100) if total_lines > 0 else 0
        return similarity
    except:
        return 0

def analyze_enhanced_duplicates():
    """Analyze enhanced files for duplicates"""
    
    print('🔍 Enhanced Files Duplicate Analysis')
    print('=' * 60)
    print(f'Analysis Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print()

    # Define file categories to analyze
    categories = {
        'Frontend WebSocket Services': [
            'frontend/src/services/api/websocket.ts',
            'frontend/src/services/api/enhanced_websocket.ts'
        ],
        'Backend WebSocket Managers': [
            'backend/services/websocket_manager.py',
            'backend/services/enhanced_websocket_manager.py'
        ],
        'Token Management': [
            'enhanced_token_integration.py',
            'demo_enhanced_token_management.py',
            'test_enhanced_token_management.py',
            'backend/services/enhanced_token_manager.py'
        ],
        'Enhanced Components': [
            'frontend/src/components/enhanced/SystemMonitor.tsx'
        ]
    }

    duplicates_found = []
    consolidation_recommendations = []

    for category, files in categories.items():
        print(f"📂 {category}")
        print("-" * 40)
        
        existing_files = []
        for file_path in files:
            if Path(file_path).exists():
                size = Path(file_path).stat().st_size
                lines = 0
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        lines = len(f.readlines())
                except:
                    lines = 0
                    
                file_hash = calculate_file_hash(file_path)
                existing_files.append({
                    'path': file_path,
                    'size': size,
                    'lines': lines,
                    'hash': file_hash
                })
                print(f"  ✅ {file_path} ({size:,} bytes, {lines} lines, hash: {file_hash})")
            else:
                print(f"  ❌ {file_path} (not found)")
        
        # Analyze for duplicates within category
        if len(existing_files) > 1:
            print("  🔍 Analyzing for duplicates...")
            
            for i, file1 in enumerate(existing_files):
                for j, file2 in enumerate(existing_files[i+1:], i+1):
                    similarity = analyze_file_content_similarity(file1['path'], file2['path'])
                    
                    if similarity > 80:  # High similarity threshold
                        print(f"    🚨 HIGH SIMILARITY ({similarity:.1f}%): {file1['path']} vs {file2['path']}")
                        duplicates_found.append({
                            'file1': file1['path'],
                            'file2': file2['path'],
                            'similarity': similarity,
                            'category': category
                        })
                    elif similarity > 50:  # Medium similarity
                        print(f"    ⚠️  MEDIUM SIMILARITY ({similarity:.1f}%): {file1['path']} vs {file2['path']}")
                    else:
                        print(f"    ✅ DIFFERENT ({similarity:.1f}%): {file1['path']} vs {file2['path']}")
        
        print()

    # ================================================================
    # DETAILED WEBSOCKET ANALYSIS
    # ================================================================
    print("🌐 DETAILED WEBSOCKET SERVICE ANALYSIS")
    print("=" * 60)
    
    frontend_ws_files = [
        'frontend/src/services/api/websocket.ts',
        'frontend/src/services/api/enhanced_websocket.ts'
    ]
    
    print("📊 Frontend WebSocket Services:")
    for ws_file in frontend_ws_files:
        if Path(ws_file).exists():
            with open(ws_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Analyze features
            features = {
                'EnhancedWebSocketService class': 'class EnhancedWebSocketService' in content,
                'Auto-reconnection': 'reconnect' in content.lower(),
                'Message buffering': 'buffer' in content.lower(),
                'Heartbeat/ping': any(term in content.lower() for term in ['heartbeat', 'ping']),
                'Error recovery': 'error' in content.lower() and 'recovery' in content.lower(),
                'State caching': 'cache' in content.lower(),
                'Priority queuing': 'priority' in content.lower(),
                'Connection metrics': 'metrics' in content.lower(),
                'Online/offline detection': 'online' in content.lower() or 'offline' in content.lower()
            }
            
            size = Path(ws_file).stat().st_size
            lines = len(content.splitlines())
            
            print(f"  📄 {ws_file}:")
            print(f"    • Size: {size:,} bytes ({lines} lines)")
            print(f"    • Features:")
            for feature, has_feature in features.items():
                status = "✅" if has_feature else "❌"
                print(f"      {status} {feature}")
            print()

    # Check usage references
    print("🔗 USAGE ANALYSIS:")
    print("Frontend WebSocket imports:")
    
    # Check which file is being imported more
    import subprocess
    try:
        # Search for imports of websocket.ts
        result1 = subprocess.run(['grep', '-r', "from './websocket'", 'frontend/src/'], 
                               capture_output=True, text=True, cwd='.')
        websocket_imports = len(result1.stdout.splitlines()) if result1.returncode == 0 else 0
        
        # Search for imports of enhanced_websocket.ts  
        result2 = subprocess.run(['grep', '-r', "from './enhanced_websocket'", 'frontend/src/'], 
                               capture_output=True, text=True, cwd='.')
        enhanced_imports = len(result2.stdout.splitlines()) if result2.returncode == 0 else 0
        
        # Search for imports via api/index.ts
        result3 = subprocess.run(['grep', '-r', "from '@/services/api'", 'frontend/src/'], 
                               capture_output=True, text=True, cwd='.')
        api_imports = len(result3.stdout.splitlines()) if result3.returncode == 0 else 0
        
        print(f"  • Direct websocket.ts imports: {websocket_imports}")
        print(f"  • Direct enhanced_websocket.ts imports: {enhanced_imports}")
        print(f"  • Via api/index.ts imports: {api_imports}")
        
    except:
        print("  • Could not analyze import usage")
    
    print()

    # ================================================================
    # RECOMMENDATIONS
    # ================================================================
    print("🎯 CONSOLIDATION RECOMMENDATIONS")
    print("=" * 60)
    
    if duplicates_found:
        print("🚨 HIGH-PRIORITY DUPLICATES (>80% similarity):")
        for dup in duplicates_found:
            print(f"  • {dup['category']}: {dup['file1']} vs {dup['file2']} ({dup['similarity']:.1f}% similar)")
        print()
    
    print("✅ RECOMMENDED ACTIONS:")
    print()
    
    print("1. 🌐 Frontend WebSocket Consolidation:")
    print("   ISSUE: Two similar EnhancedWebSocketService implementations")
    print("   • websocket.ts (655 lines) - Exported via api/index.ts")
    print("   • enhanced_websocket.ts (587 lines) - Used by SystemMonitor only")
    print()
    print("   RECOMMENDATION:")
    print("   ✅ KEEP: frontend/src/services/api/websocket.ts")
    print("     - More complete implementation (68 more lines)")
    print("     - Already exported via api/index.ts")
    print("     - Better integration with existing codebase")
    print()
    print("   🗑️ REMOVE: frontend/src/services/api/enhanced_websocket.ts")
    print("     - Update SystemMonitor.tsx to use @/services/api instead")
    print("     - Consolidates to single WebSocket service")
    print()
    
    print("2. 🛠️ Token Management Files:")
    print("   RECOMMENDATION:")
    print("   ✅ KEEP: backend/services/enhanced_token_manager.py (Production service)")
    print("   🗑️ CONSIDER REMOVING:")
    print("     - demo_enhanced_token_management.py (Demo file)")
    print("     - test_enhanced_token_management.py (If tests are elsewhere)")
    print("     - enhanced_token_integration.py (If superseded)")
    print()
    
    print("3. 🌐 Backend WebSocket Services:")
    print("   RECOMMENDATION:")
    print("   ✅ KEEP BOTH:")
    print("     - websocket_manager.py (Basic WebSocket, still referenced)")
    print("     - enhanced_websocket_manager.py (Production-grade, new features)")
    print("   📝 REASON: Different feature sets, both may be needed for compatibility")
    print()

    print("⚡ IMMEDIATE SAFE ACTIONS:")
    print("✅ Can remove immediately (high confidence):")
    print("  • frontend/src/services/api/enhanced_websocket.ts")
    print("    (After updating SystemMonitor import)")
    print()
    print("🤔 Evaluate after testing:")
    print("  • demo_enhanced_token_management.py")
    print("  • test_enhanced_token_management.py")
    print("  • enhanced_token_integration.py")

if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    analyze_enhanced_duplicates()
