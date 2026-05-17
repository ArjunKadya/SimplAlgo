#!/usr/bin/env python3
"""
Pre-removal database status check
"""

import sqlite3
import os
from pathlib import Path

def check_database_status():
    print('🔍 Final Database File Analysis Before Removal')
    print('=' * 50)

    # Check unified database status
    unified_db = 'db/unified_trading.db'
    if os.path.exists(unified_db):
        conn = sqlite3.connect(unified_db)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM historical_data')
        hist_count = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM trading_signals')
        sig_count = cursor.fetchone()[0]
        size = Path(unified_db).stat().st_size / 1024
        print(f'✅ Unified Database Status:')
        print(f'   • File: {unified_db} ({size:.1f} KB)')
        print(f'   • Historical records: {hist_count:,}')
        print(f'   • Signal records: {sig_count:,}')
        print(f'   • Status: OPERATIONAL')
        conn.close()
    else:
        print('❌ Unified database not found!')
        return False

    print()

    # Check old database files
    old_dbs = ['db/historical_data.db', 'db/signals.db', 'db/smart_data.db']
    removal_safe = True
    
    for db_path in old_dbs:
        if os.path.exists(db_path):
            size = Path(db_path).stat().st_size / 1024
            print(f'📊 {db_path}: {size:.1f} KB - EXISTS')
        else:
            print(f'❌ {db_path}: NOT FOUND')
            removal_safe = False

    print()

    # Check backup status
    backup_dir = 'db/backup_20250825_155117'
    if os.path.exists(backup_dir):
        print(f'✅ Backup Directory: {backup_dir}')
        for backup_file in Path(backup_dir).glob('*.db'):
            size = backup_file.stat().st_size / 1024
            print(f'   • {backup_file.name}: {size:.1f} KB')
    else:
        print('❌ Backup directory not found!')
        removal_safe = False

    return removal_safe

if __name__ == "__main__":
    check_database_status()
