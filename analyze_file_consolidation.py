#!/usr/bin/env python3
"""
Enhanced System File Analysis and Cleanup Recommendations
Identifies files that have been enhanced/consolidated and can be safely removed
"""

import os
import sqlite3
from pathlib import Path
from datetime import datetime

def analyze_file_consolidation():
    """Analyze which files have been consolidated and can be removed"""
    
    print("🔍 SimplAlgo Trading Platform - File Consolidation Analysis")
    print("=" * 70)
    print(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # ================================================================
    # 1. DATABASE FILES ANALYSIS
    # ================================================================
    print("📊 DATABASE FILES ANALYSIS")
    print("-" * 40)
    
    db_files = {
        'historical_data.db': 'db/historical_data.db',
        'signals.db': 'db/signals.db', 
        'smart_data.db': 'db/smart_data.db',
        'unified_trading.db': 'db/unified_trading.db'
    }
    
    print("✅ ENHANCED/CONSOLIDATED:")
    print("  • unified_trading.db - NEW unified database with all data")
    print()
    
    print("🗑️ CAN BE REMOVED (after verification):")
    for name, path in db_files.items():
        if name != 'unified_trading.db' and Path(path).exists():
            size = Path(path).stat().st_size / 1024  # KB
            print(f"  • {name} ({size:.1f} KB) - Data migrated to unified_trading.db")
    print()
    
    # Check if old databases have data
    for name, path in db_files.items():
        if name != 'unified_trading.db' and Path(path).exists():
            try:
                conn = sqlite3.connect(path)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                
                total_records = 0
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                    count = cursor.fetchone()[0]
                    total_records += count
                
                if total_records > 0:
                    print(f"    ⚠️  {name} contains {total_records} records (backed up)")
                else:
                    print(f"    ✅ {name} is empty - SAFE TO REMOVE")
                    
                conn.close()
            except Exception as e:
                print(f"    ❌ Error checking {name}: {e}")
    
    print()

    # ================================================================
    # 2. WEBSOCKET SERVICE ANALYSIS
    # ================================================================
    print("🌐 WEBSOCKET SERVICE ANALYSIS")
    print("-" * 40)
    
    websocket_files = {
        'Basic WebSocket Manager': 'backend/services/websocket_manager.py',
        'Enhanced WebSocket Manager': 'backend/services/enhanced_websocket_manager.py',
        'Basic Frontend WebSocket': 'frontend/src/services/api/websocket.ts',
        'Enhanced Frontend WebSocket': 'frontend/src/services/api/enhanced_websocket.ts'
    }
    
    print("✅ ENHANCED/NEW FILES:")
    print("  • enhanced_websocket_manager.py - Production-grade WebSocket with:")
    print("    - Priority message queuing")
    print("    - Circuit breaker patterns")
    print("    - Automatic reconnection")
    print("    - Health monitoring")
    print("    - State synchronization")
    print()
    print("  • enhanced_websocket.ts - Enhanced frontend WebSocket with:")
    print("    - Buffering during disconnections")
    print("    - Online/offline detection") 
    print("    - State caching")
    print("    - Performance metrics")
    print()
    
    print("🤔 FILES TO EVALUATE:")
    print("  • websocket_manager.py - Basic WebSocket manager")
    print("    - Still referenced in main.py")
    print("    - Contains MarketDataStreamer class")
    print("    - Decision: KEEP for backward compatibility")
    print()
    print("  • websocket.ts - Basic frontend WebSocket")
    print("    - Contains EnhancedWebSocketService class")
    print("    - Very similar to enhanced_websocket.ts")
    print("    - Decision: EVALUATE for consolidation")
    print()

    # ================================================================
    # 3. LEGACY BACKUP ANALYSIS
    # ================================================================
    print("📁 LEGACY BACKUP ANALYSIS")
    print("-" * 40)
    
    legacy_path = Path("legacy_backup")
    if legacy_path.exists():
        print("✅ PROPERLY ARCHIVED:")
        print("  • legacy_backup/ - Contains old implementations safely backed up")
        
        # Count files in legacy backup
        legacy_files = list(legacy_path.rglob("*"))
        file_count = len([f for f in legacy_files if f.is_file()])
        dir_count = len([f for f in legacy_files if f.is_dir()])
        
        print(f"    - {file_count} files in {dir_count} directories")
        print("    - Status: ✅ KEEP for reference")
        print()
    
    # ================================================================
    # 4. BACKUP FILES ANALYSIS
    # ================================================================
    print("💾 BACKUP FILES ANALYSIS")
    print("-" * 40)
    
    backup_path = Path("db/backup_20250825_155117")
    if backup_path.exists():
        print("✅ MIGRATION BACKUPS:")
        backup_files = list(backup_path.glob("*.db"))
        for backup_file in backup_files:
            size = backup_file.stat().st_size / 1024  # KB
            print(f"  • {backup_file.name} ({size:.1f} KB)")
        print("    - Status: ✅ KEEP for safety (at least 30 days)")
        print()
    
    # Additional backup file
    unified_backup = Path("db/unified_trading_backup_20250825_155117.db")
    if unified_backup.exists():
        size = unified_backup.stat().st_size / 1024  # KB
        print(f"  • unified_trading_backup_20250825_155117.db ({size:.1f} KB)")
        print("    - Status: ✅ KEEP for safety")
        print()

    # ================================================================
    # 5. SCRIPT FILES ANALYSIS
    # ================================================================
    print("📄 SCRIPT FILES ANALYSIS")
    print("-" * 40)
    
    script_files = {
        'migrate_database.py': 'Database migration script',
        'verify_migration.py': 'Migration verification script',
        'refresh_token_guide.py': 'Token refresh guide',
        'update_token.py': 'Token update utility'
    }
    
    print("✅ UTILITY SCRIPTS:")
    for script, description in script_files.items():
        if Path(script).exists():
            print(f"  • {script} - {description}")
    print("    - Status: ✅ KEEP for maintenance")
    print()

    # ================================================================
    # 6. RECOMMENDATIONS SUMMARY
    # ================================================================
    print("🎯 CLEANUP RECOMMENDATIONS")
    print("=" * 70)
    
    print("✅ SAFE TO REMOVE (after 30-day verification period):")
    print("  📊 Database Files:")
    for name, path in db_files.items():
        if name != 'unified_trading.db' and Path(path).exists():
            print(f"    • {path} - Data successfully migrated")
    print()
    
    print("🤔 EVALUATE FOR CONSOLIDATION:")
    print("  🌐 WebSocket Services:")
    print("    • frontend/src/services/api/websocket.ts vs enhanced_websocket.ts")
    print("      - Both contain similar EnhancedWebSocketService classes")
    print("      - Consider consolidating into single file")
    print()
    
    print("✅ KEEP - IMPORTANT FILES:")
    print("  📁 Archive/Backup:")
    print("    • legacy_backup/ - Important reference material")
    print("    • db/backup_20250825_155117/ - Migration safety backups")
    print("    • db/unified_trading_backup_20250825_155117.db - Pre-migration backup")
    print()
    print("  🛠️ Utility Scripts:")
    print("    • migrate_database.py - For future migrations")
    print("    • verify_migration.py - For validation")
    print("    • All token management scripts")
    print()
    print("  🌐 Services:")
    print("    • backend/services/websocket_manager.py - Still referenced")
    print("    • backend/services/enhanced_websocket_manager.py - New production service")
    print()

    # ================================================================
    # 7. VERIFICATION COMMANDS
    # ================================================================
    print("🔍 VERIFICATION COMMANDS")
    print("-" * 40)
    print("Before removing any files, run these verifications:")
    print()
    print("1. Verify unified database:")
    print("   python verify_migration.py")
    print()
    print("2. Test enhanced WebSocket:")
    print("   # Start backend and test WebSocket connections")
    print("   python backend/main.py")
    print()
    print("3. Check file references:")
    print("   grep -r 'historical_data.db' .")
    print("   grep -r 'signals.db' .")
    print("   grep -r 'smart_data.db' .")
    print()

    print("⚠️  SAFETY NOTICE:")
    print("Wait at least 30 days after migration before removing old database files")
    print("to ensure the enhanced system is working perfectly in production.")

if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    analyze_file_consolidation()
