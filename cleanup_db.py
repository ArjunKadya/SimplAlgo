#!/usr/bin/env python3

"""
Database Cleanup Utility
Clean up old historical data before loading F&O focused dataset
"""

import asyncio
import logging
import sqlite3
from pathlib import Path
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database paths
DB_PATHS = [
    "db/unified_trading.db",
    "db/historical_data.db", 
    "db/smart_data.db",
    "backend/database/historical_data.db",
    "backend/database/smart_data.db"
]

async def cleanup_database():
    """Clean up old historical data"""
    
    logger.info("🧹 DATABASE CLEANUP UTILITY")
    logger.info("=" * 50)
    
    total_cleaned = 0
    
    for db_path in DB_PATHS:
        db_file = Path(db_path)
        
        if not db_file.exists():
            logger.info(f"⏭️  Skipping {db_path} (not found)")
            continue
            
        logger.info(f"🗂️  Processing {db_path}...")
        
        try:
            # Get file size before cleanup
            size_before = db_file.stat().st_size / (1024 * 1024)  # MB
            
            # Connect and analyze
            conn = sqlite3.connect(str(db_file))
            cursor = conn.cursor()
            
            # Get table info
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            logger.info(f"   📊 Tables found: {tables}")
            
            records_before = 0
            records_after = 0
            
            # Count records in each table
            for table in tables:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
                    count = cursor.fetchone()[0]
                    records_before += count
                    logger.info(f"   📈 {table}: {count:,} records")
                except Exception as e:
                    logger.warning(f"   ⚠️  Could not count {table}: {e}")
            
            # Clean up historical data tables
            if 'historical_data' in tables:
                logger.info("   🧽 Cleaning historical_data table...")
                cursor.execute("DELETE FROM historical_data")
                cleaned = cursor.rowcount
                logger.info(f"   ✅ Deleted {cleaned:,} historical records")
                total_cleaned += cleaned
            
            if 'smart_historical_data' in tables:
                logger.info("   🧽 Cleaning smart_historical_data table...")
                cursor.execute("DELETE FROM smart_historical_data")
                cleaned = cursor.rowcount
                logger.info(f"   ✅ Deleted {cleaned:,} smart cache records")
                total_cleaned += cleaned
            
            if 'smart_data_cache' in tables:
                logger.info("   🧽 Cleaning smart_data_cache table...")
                cursor.execute("DELETE FROM smart_data_cache")
                cleaned = cursor.rowcount
                logger.info(f"   ✅ Deleted {cleaned:,} cache records")
                total_cleaned += cleaned
            
            if 'candle_data' in tables:
                logger.info("   🧽 Cleaning candle_data table...")
                cursor.execute("DELETE FROM candle_data")
                cleaned = cursor.rowcount
                logger.info(f"   ✅ Deleted {cleaned:,} candle records")
                total_cleaned += cleaned
            
            # Clean strategy signals from previous runs
            if 'strategy_signals' in tables:
                logger.info("   🧽 Cleaning strategy_signals table...")
                cursor.execute("DELETE FROM strategy_signals")
                cleaned = cursor.rowcount
                logger.info(f"   ✅ Deleted {cleaned:,} strategy signals")
                total_cleaned += cleaned
            
            # Reset sequences
            if 'sqlite_sequence' in tables:
                logger.info("   🔄 Resetting sequences...")
                cursor.execute("DELETE FROM sqlite_sequence")
            
            # Commit all changes first
            conn.commit()
            conn.close()
            
            # Optimize database with a new connection (VACUUM requires autocommit mode)
            logger.info("   🔧 Optimizing database...")
            conn = sqlite3.connect(str(db_file))
            conn.execute("VACUUM")
            conn.execute("ANALYZE")
            conn.close()
            
            # Count records after cleanup (reconnect to get fresh counts)
            conn_count = sqlite3.connect(str(db_file))
            cursor_count = conn_count.cursor()
            
            for table in tables:
                try:
                    cursor_count.execute(f"SELECT COUNT(*) FROM `{table}`")
                    count = cursor_count.fetchone()[0]
                    records_after += count
                except Exception as e:
                    pass
            
            conn_count.close()
            
            # Get file size after cleanup
            size_after = db_file.stat().st_size / (1024 * 1024)  # MB
            
            logger.info(f"   📊 Records: {records_before:,} → {records_after:,}")
            logger.info(f"   💾 Size: {size_before:.1f}MB → {size_after:.1f}MB")
            logger.info(f"   💚 Cleaned successfully!")
            
        except Exception as e:
            logger.error(f"   ❌ Error cleaning {db_path}: {e}")
    
    logger.info("\n" + "=" * 50)
    logger.info("🎉 CLEANUP COMPLETE!")
    logger.info(f"📊 Total records cleaned: {total_cleaned:,}")
    logger.info("✅ Database ready for F&O data loading")

async def backup_database():
    """Create backup of current database before cleanup"""
    
    logger.info("💾 CREATING BACKUP")
    logger.info("-" * 30)
    
    backup_dir = Path("db/backups")
    backup_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    for db_path in DB_PATHS:
        db_file = Path(db_path)
        
        if not db_file.exists():
            continue
            
        backup_name = f"{db_file.stem}_backup_{timestamp}.db"
        backup_path = backup_dir / backup_name
        
        try:
            # Copy database file
            import shutil
            shutil.copy2(str(db_file), str(backup_path))
            
            size_mb = backup_path.stat().st_size / (1024 * 1024)
            logger.info(f"✅ Backed up {db_path} → {backup_path} ({size_mb:.1f}MB)")
            
        except Exception as e:
            logger.error(f"❌ Failed to backup {db_path}: {e}")

def show_cleanup_options():
    """Show cleanup options"""
    print("🧹 DATABASE CLEANUP UTILITY")
    print("=" * 40)
    print("Options:")
    print("  python cleanup_db.py backup    # Create backup first")
    print("  python cleanup_db.py clean     # Clean old data")
    print("  python cleanup_db.py both      # Backup then clean")
    print("  python cleanup_db.py status    # Show database status")
    print()
    print("⚠️  WARNING: Cleanup will delete all historical data!")
    print("💡 Recommendation: Use 'both' to backup before cleaning")

async def show_database_status():
    """Show current database status"""
    
    logger.info("📊 DATABASE STATUS")
    logger.info("=" * 40)
    
    total_size = 0
    total_records = 0
    
    for db_path in DB_PATHS:
        db_file = Path(db_path)
        
        if not db_file.exists():
            logger.info(f"❌ {db_path}: Not found")
            continue
            
        try:
            size_mb = db_file.stat().st_size / (1024 * 1024)
            total_size += size_mb
            
            conn = sqlite3.connect(str(db_file))
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            db_records = 0
            for table in tables:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
                    count = cursor.fetchone()[0]
                    db_records += count
                except:
                    pass
            
            total_records += db_records
            conn.close()
            
            logger.info(f"✅ {db_path}: {size_mb:.1f}MB, {db_records:,} records")
            
        except Exception as e:
            logger.error(f"❌ {db_path}: Error - {e}")
    
    logger.info("-" * 40)
    logger.info(f"📊 Total: {total_size:.1f}MB, {total_records:,} records")

def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        show_cleanup_options()
        return
    
    action = sys.argv[1].lower()
    
    if action == "backup":
        asyncio.run(backup_database())
    elif action == "clean":
        asyncio.run(cleanup_database())
    elif action == "both":
        asyncio.run(backup_database())
        asyncio.run(cleanup_database())
    elif action == "status":
        asyncio.run(show_database_status())
    else:
        show_cleanup_options()

if __name__ == "__main__":
    main()
