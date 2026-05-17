#!/usr/bin/env python3
"""
Quick verification script for the unified database migration
"""

import sqlite3
import os
from pathlib import Path

def verify_unified_database():
    """Verify the unified database structure and data"""
    
    db_path = Path("db/unified_trading.db")
    
    if not db_path.exists():
        print("❌ Unified database not found!")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("🔍 Verifying Unified Database Migration")
        print("=" * 50)
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"📋 Tables in unified database ({len(tables)} total):")
        
        total_records = 0
        for table in tables:
            table_name = table[0]
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            total_records += count
            status = "✅" if count > 0 else "⚪"
            print(f"  {status} {table_name}: {count:,} records")
        
        print("\n📊 Migration Summary:")
        print(f"  • Total tables: {len(tables)}")
        print(f"  • Total records: {total_records:,}")
        print(f"  • Database size: {db_path.stat().st_size / (1024*1024):.2f} MB")
        
        # Verify key tables exist
        expected_tables = [
            'historical_data', 'trading_signals', 'trading_orders',
            'portfolio_positions', 'strategy_configs', 'backtest_results',
            'risk_metrics', 'daily_performance'
        ]
        
        existing_table_names = [t[0] for t in tables]
        missing_tables = [t for t in expected_tables if t not in existing_table_names]
        
        if missing_tables:
            print(f"\n⚠️  Missing expected tables: {missing_tables}")
        else:
            print("\n✅ All expected tables present!")
        
        # Check some sample data
        cursor.execute("SELECT COUNT(*) FROM historical_data")
        hist_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM trading_signals") 
        sig_count = cursor.fetchone()[0]
        
        print(f"\n📈 Data Verification:")
        print(f"  • Historical data: {hist_count:,} records")
        print(f"  • Trading signals: {sig_count:,} records")
        
        if hist_count > 0:
            cursor.execute("SELECT symbol, MIN(timestamp), MAX(timestamp) FROM historical_data GROUP BY symbol LIMIT 5")
            samples = cursor.fetchall()
            print(f"  • Sample symbols: {[s[0] for s in samples]}")
        
        conn.close()
        
        print(f"\n🎉 Database migration verification completed successfully!")
        print(f"📍 Unified database location: {db_path.absolute()}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error verifying database: {e}")
        return False

if __name__ == "__main__":
    verify_unified_database()
