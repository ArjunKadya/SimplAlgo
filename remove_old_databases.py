#!/usr/bin/env python3
"""
Safe Database File Removal Script
Removes old database files after verifying backups and unified database
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

def safe_remove_old_databases():
    print('🗑️ SimplAlgo Database Cleanup - Safe Removal')
    print('=' * 50)
    print(f'Removal Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print()

    # Files to remove
    old_db_files = [
        'db/historical_data.db',
        'db/signals.db', 
        'db/smart_data.db'
    ]

    # Verify prerequisites
    print("🔍 Pre-removal Verification:")
    
    # 1. Check unified database exists and has data
    unified_db = Path('db/unified_trading.db')
    if not unified_db.exists():
        print("❌ ABORT: Unified database not found!")
        return False
        
    import sqlite3
    conn = sqlite3.connect(str(unified_db))
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM historical_data')
    hist_count = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM trading_signals')
    sig_count = cursor.fetchone()[0]
    conn.close()
    
    if hist_count == 0 and sig_count == 0:
        print("❌ ABORT: Unified database appears empty!")
        return False
    
    print(f"✅ Unified database operational ({hist_count} historical, {sig_count} signals)")
    
    # 2. Check backups exist
    backup_dir = Path('db/backup_20250825_155117')
    if not backup_dir.exists():
        print("❌ ABORT: Backup directory not found!")
        return False
    
    backup_files = list(backup_dir.glob('*.db'))
    if len(backup_files) < 3:
        print("❌ ABORT: Incomplete backup files!")
        return False
        
    print(f"✅ Backup directory verified ({len(backup_files)} backup files)")
    
    # 3. Create additional safety backup before removal
    safety_backup_dir = Path(f'db/pre_removal_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
    safety_backup_dir.mkdir(exist_ok=True)
    
    print(f"📦 Creating additional safety backup at: {safety_backup_dir}")
    
    for db_file in old_db_files:
        if Path(db_file).exists():
            backup_name = Path(db_file).name.replace('.db', '_final_backup.db')
            backup_path = safety_backup_dir / backup_name
            shutil.copy2(db_file, backup_path)
            size = backup_path.stat().st_size / 1024
            print(f"   ✅ Backed up {db_file} → {backup_path} ({size:.1f} KB)")
    
    print()
    
    # 4. Perform removal
    print("🗑️ Removing old database files:")
    
    removed_files = []
    total_space_freed = 0
    
    for db_file in old_db_files:
        file_path = Path(db_file)
        if file_path.exists():
            size = file_path.stat().st_size / 1024  # KB
            total_space_freed += size
            
            try:
                os.remove(file_path)
                print(f"   ✅ Removed: {db_file} ({size:.1f} KB)")
                removed_files.append(db_file)
            except Exception as e:
                print(f"   ❌ Failed to remove {db_file}: {e}")
                return False
        else:
            print(f"   ⚠️  File not found: {db_file}")
    
    print()
    print("📊 Removal Summary:")
    print(f"   • Files removed: {len(removed_files)}")
    print(f"   • Space freed: {total_space_freed:.1f} KB")
    print(f"   • Safety backups created: {len(list(safety_backup_dir.glob('*.db')))}")
    print()
    
    print("✅ Database cleanup completed successfully!")
    print()
    print("📝 Next Steps:")
    print("   1. Test the enhanced system to ensure everything works")
    print("   2. If issues arise, restore from backups:")
    print(f"      - Recent backups: {backup_dir}")
    print(f"      - Final safety backups: {safety_backup_dir}")
    print("   3. After 30 days of stable operation, you can remove backup directories")
    
    return True

if __name__ == "__main__":
    success = safe_remove_old_databases()
    if not success:
        print("\n❌ Removal aborted due to safety checks. Please verify system status.")
    else:
        print("\n🎉 Old database files successfully removed!")
        print("Your enhanced SimplAlgo platform is now running with the unified database only.")
