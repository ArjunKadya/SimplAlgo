#!/usr/bin/env python3
"""
Database Migration Script for SimplAlgo Trading Platform
Migrates data from scattered SQLite files to unified database structure
"""

import asyncio
import sqlite3
import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import sys
import os

# Add the backend directory to the path
sys.path.append(str(Path(__file__).parent / "backend"))

from backend.services.unified_database import UnifiedTradingDatabase, DatabaseConfig

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DatabaseMigrator:
    """
    Handles migration from old database structure to new unified structure
    """
    
    def __init__(self):
        self.old_databases = {
            'historical': 'db/historical_data.db',
            'signals': 'db/signals.db',
            'smart_data': 'db/smart_data.db'
        }
        
        # Initialize unified database
        self.unified_db = UnifiedTradingDatabase(DatabaseConfig(
            db_path="db/unified_trading.db"
        ))
        
        self.migration_stats = {
            'historical_data': 0,
            'signals': 0,
            'smart_data': 0,
            'errors': 0
        }
    
    async def run_migration(self):
        """Run the complete migration process"""
        logger.info("Starting database migration to unified structure")
        
        try:
            # Create backup of existing databases
            await self.create_backups()
            
            # Migrate each database
            await self.migrate_historical_data()
            await self.migrate_signals_data()
            await self.migrate_smart_data()
            
            # Verify migration
            await self.verify_migration()
            
            # Print results
            await self.print_migration_summary()
            
            logger.info("Database migration completed successfully")
            
        except Exception as e:
            logger.error(f"Migration failed: {e}")
            raise
    
    async def create_backups(self):
        """Create backups of existing databases"""
        logger.info("Creating backups of existing databases")
        
        backup_dir = Path("db/backup_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
        backup_dir.mkdir(exist_ok=True)
        
        for name, path in self.old_databases.items():
            if Path(path).exists():
                backup_path = backup_dir / f"{name}_backup.db"
                import shutil
                shutil.copy2(path, backup_path)
                logger.info(f"Backed up {path} to {backup_path}")
    
    async def migrate_historical_data(self):
        """Migrate historical data from old structure"""
        logger.info("Migrating historical data")
        
        old_db_path = self.old_databases['historical']
        if not Path(old_db_path).exists():
            logger.warning(f"Historical database not found: {old_db_path}")
            return
        
        try:
            conn = sqlite3.connect(old_db_path)
            conn.row_factory = sqlite3.Row
            
            # Get all historical data
            cursor = conn.execute("""
                SELECT * FROM historical_data 
                ORDER BY timestamp
            """)
            
            batch_size = 1000
            batch = []
            
            for row in cursor:
                # Convert row to dictionary and transform format
                data = dict(row)
                
                # Add missing fields with defaults
                if 'symbol' not in data:
                    data['symbol'] = self.infer_symbol_from_token(data.get('instrument_token', 0))
                if 'exchange' not in data:
                    data['exchange'] = 'NSE'
                if 'oi' not in data:
                    data['oi'] = 0
                if 'data_source' not in data:
                    data['data_source'] = 'migrated'
                if 'quality_score' not in data:
                    data['quality_score'] = 1.0
                
                batch.append(data)
                
                if len(batch) >= batch_size:
                    await self.unified_db.store_historical_data(batch)
                    self.migration_stats['historical_data'] += len(batch)
                    logger.info(f"Migrated {self.migration_stats['historical_data']} historical records")
                    batch = []
            
            # Process remaining batch
            if batch:
                await self.unified_db.store_historical_data(batch)
                self.migration_stats['historical_data'] += len(batch)
            
            conn.close()
            logger.info(f"Historical data migration completed: {self.migration_stats['historical_data']} records")
            
        except Exception as e:
            logger.error(f"Error migrating historical data: {e}")
            self.migration_stats['errors'] += 1
    
    async def migrate_signals_data(self):
        """Migrate signals data from old structure"""
        logger.info("Migrating signals data")
        
        old_db_path = self.old_databases['signals']
        if not Path(old_db_path).exists():
            logger.warning(f"Signals database not found: {old_db_path}")
            return
        
        try:
            conn = sqlite3.connect(old_db_path)
            conn.row_factory = sqlite3.Row
            
            # Check what tables exist
            cursor = conn.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name LIKE '%signal%'
            """)
            
            tables = [row[0] for row in cursor.fetchall()]
            logger.info(f"Found signal tables: {tables}")
            
            for table in tables:
                try:
                    cursor = conn.execute(f"SELECT * FROM {table}")
                    
                    for row in cursor:
                        # Convert to unified signal format
                        signal_data = self.convert_signal_format(dict(row))
                        
                        if signal_data:
                            await self.unified_db.store_signal(signal_data)
                            self.migration_stats['signals'] += 1
                            
                            if self.migration_stats['signals'] % 100 == 0:
                                logger.info(f"Migrated {self.migration_stats['signals']} signals")
                
                except Exception as e:
                    logger.error(f"Error migrating table {table}: {e}")
                    self.migration_stats['errors'] += 1
            
            conn.close()
            logger.info(f"Signals migration completed: {self.migration_stats['signals']} records")
            
        except Exception as e:
            logger.error(f"Error migrating signals: {e}")
            self.migration_stats['errors'] += 1
    
    async def migrate_smart_data(self):
        """Migrate smart data from old structure"""
        logger.info("Migrating smart data")
        
        old_db_path = self.old_databases['smart_data']
        if not Path(old_db_path).exists():
            logger.warning(f"Smart data database not found: {old_db_path}")
            return
        
        try:
            conn = sqlite3.connect(old_db_path)
            conn.row_factory = sqlite3.Row
            
            # Get table list
            cursor = conn.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table'
            """)
            
            tables = [row[0] for row in cursor.fetchall()]
            logger.info(f"Found smart data tables: {tables}")
            
            # Migrate each table based on its purpose
            for table in tables:
                if 'historical' in table.lower():
                    await self.migrate_smart_historical_data(conn, table)
                elif 'metadata' in table.lower():
                    await self.migrate_metadata(conn, table)
                else:
                    logger.info(f"Skipping unknown table: {table}")
            
            conn.close()
            logger.info(f"Smart data migration completed: {self.migration_stats['smart_data']} records")
            
        except Exception as e:
            logger.error(f"Error migrating smart data: {e}")
            self.migration_stats['errors'] += 1
    
    async def migrate_smart_historical_data(self, conn: sqlite3.Connection, table_name: str):
        """Migrate smart historical data table"""
        try:
            cursor = conn.execute(f"SELECT * FROM {table_name}")
            
            batch = []
            for row in cursor:
                data = dict(row)
                
                # Ensure required fields exist
                if 'instrument_token' in data and 'timestamp' in data:
                    # Add missing fields
                    if 'symbol' not in data:
                        data['symbol'] = self.infer_symbol_from_token(data.get('instrument_token', 0))
                    if 'exchange' not in data:
                        data['exchange'] = 'NSE'
                    if 'data_source' not in data:
                        data['data_source'] = 'smart_data_migrated'
                    
                    batch.append(data)
                    
                    if len(batch) >= 500:
                        await self.unified_db.store_historical_data(batch)
                        self.migration_stats['smart_data'] += len(batch)
                        batch = []
            
            # Process remaining batch
            if batch:
                await self.unified_db.store_historical_data(batch)
                self.migration_stats['smart_data'] += len(batch)
                
        except Exception as e:
            logger.error(f"Error migrating smart historical table {table_name}: {e}")
            self.migration_stats['errors'] += 1
    
    async def migrate_metadata(self, conn: sqlite3.Connection, table_name: str):
        """Migrate metadata tables"""
        logger.info(f"Migrating metadata from table: {table_name}")
        # Metadata migration can be implemented based on specific needs
        pass
    
    def convert_signal_format(self, old_signal: Dict[str, Any]) -> Dict[str, Any] | None:
        """Convert old signal format to new unified format"""
        try:
            # Generate signal ID if not present
            signal_id = old_signal.get('id') or old_signal.get('signal_id') or f"migrated_{datetime.now().timestamp()}"
            
            # Map old fields to new format
            new_signal = {
                'signal_id': str(signal_id),
                'strategy_name': old_signal.get('strategy', 'unknown'),
                'symbol': old_signal.get('symbol', 'UNKNOWN'),
                'instrument_token': old_signal.get('instrument_token'),
                'signal_type': old_signal.get('action', old_signal.get('signal_type', 'HOLD')).upper(),
                'strength': old_signal.get('strength', old_signal.get('confidence', 0.5)),
                'confidence': old_signal.get('confidence', old_signal.get('strength', 0.5)),
                'entry_price': old_signal.get('price', old_signal.get('entry_price')),
                'target_price': old_signal.get('target', old_signal.get('target_price')),
                'stop_loss': old_signal.get('stop_loss', old_signal.get('sl')),
                'quantity': old_signal.get('quantity', old_signal.get('qty')),
                'metadata': json.dumps({
                    'migrated_from': 'old_signals_db',
                    'original_data': {k: v for k, v in old_signal.items() if k not in [
                        'id', 'signal_id', 'strategy', 'symbol', 'action', 'signal_type'
                    ]}
                }),
                'expires_at': old_signal.get('expires_at')
            }
            
            # Clean up None values
            return {k: v for k, v in new_signal.items() if v is not None}
            
        except Exception as e:
            logger.error(f"Error converting signal format: {e}")
            return None
    
    def infer_symbol_from_token(self, token: int) -> str:
        """Infer symbol from instrument token"""
        # Common NIFTY/BANKNIFTY tokens (you may need to update these)
        token_map = {
            256265: 'NIFTY',
            260105: 'BANKNIFTY',
            # Add more mappings as needed
        }
        
        return token_map.get(token, f'TOKEN_{token}')
    
    async def verify_migration(self):
        """Verify the migration was successful"""
        logger.info("Verifying migration results")
        
        try:
            stats = await self.unified_db.get_database_stats()
            logger.info("Migration verification:")
            logger.info(f"  Historical data records: {stats.get('historical_data_count', 0)}")
            logger.info(f"  Trading signals: {stats.get('trading_signals_count', 0)}")
            logger.info(f"  Database size: {stats.get('database_size_mb', 0)} MB")
            
        except Exception as e:
            logger.error(f"Error during verification: {e}")
            self.migration_stats['errors'] += 1
    
    async def print_migration_summary(self):
        """Print summary of migration results"""
        logger.info("=== MIGRATION SUMMARY ===")
        logger.info(f"Historical data records migrated: {self.migration_stats['historical_data']}")
        logger.info(f"Signal records migrated: {self.migration_stats['signals']}")
        logger.info(f"Smart data records migrated: {self.migration_stats['smart_data']}")
        logger.info(f"Errors encountered: {self.migration_stats['errors']}")
        
        total_migrated = (self.migration_stats['historical_data'] + 
                         self.migration_stats['signals'] + 
                         self.migration_stats['smart_data'])
        
        logger.info(f"Total records migrated: {total_migrated}")
        
        if self.migration_stats['errors'] == 0:
            logger.info("✅ Migration completed successfully with no errors!")
        else:
            logger.warning(f"⚠️  Migration completed with {self.migration_stats['errors']} errors")


async def main():
    """Main migration function"""
    print("SimplAlgo Trading Platform - Database Migration Script")
    print("=" * 60)
    
    # Check if unified database already exists
    unified_path = Path("db/unified_trading.db")
    if unified_path.exists():
        response = input(f"Unified database already exists at {unified_path}. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Migration cancelled.")
            return
        
        # Backup existing unified database
        backup_path = f"db/unified_trading_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        import shutil
        shutil.copy2(unified_path, backup_path)
        print(f"Existing unified database backed up to: {backup_path}")
    
    # Run migration
    migrator = DatabaseMigrator()
    await migrator.run_migration()
    
    print("\nMigration completed!")
    print("You can now use the unified database with enhanced features.")
    print("Old database files have been backed up and can be removed if migration is successful.")


if __name__ == "__main__":
    asyncio.run(main())
