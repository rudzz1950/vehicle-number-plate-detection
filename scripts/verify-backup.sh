#!/bin/bash

# Exit on error
set -e

echo "🔍 Starting Backup Verification..."

# Load environment variables
if [ -f ../.env ]; then
    export $(grep -v '^#' ../.env | xargs)
fi

# Set default values if not set in .env
BACKUP_DIR=${BACKUP_DIR:-"../db_backup"}
LATEST_BACKUP=$(ls -t "$BACKUP_DIR"/*.sql.gz | head -n 1)
VERIFY_DB="backup_verify_$(date +%s)"

echo "📦 Latest backup: $LATEST_BACKUP"

# Check if backup exists
if [ ! -f "$LATEST_BACKUP" ]; then
    echo "❌ No backup file found!"
    exit 1
fi

# Create a temporary database for verification
echo "🔄 Creating temporary database for verification..."
docker exec -i alpr-db psql -U $POSTGRES_USER -c "CREATE DATABASE $VERIFY_DB;"

# Restore the backup
echo "🔄 Restoring backup to temporary database..."
gunzip -c "$LATEST_BACKUP" | docker exec -i alpr-db psql -U $POSTGRES_USER -d $VERIFY_DB

# Verify the restore was successful
echo "🔍 Verifying database integrity..."
TABLES=$(docker exec -i alpr-db psql -U $POSTGRES_USER -d $VERIFY_DB -t -c "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public';" | tr -d '[:space:]')
ROWS=$(docker exec -i alpr-db psql -U $POSTGRES_USER -d $VERIFY_DB -t -c "SELECT sum(reltuples) FROM pg_class WHERE relkind = 'r' AND relnamespace = (SELECT oid FROM pg_namespace WHERE nspname = 'public');" | tr -d '[:space:]')

if [ "$TABLES" -gt 0 ] && [ "$ROWS" -gt 0 ]; then
    echo "✅ Backup verification successful!"
    echo "   Tables: $TABLES"
    echo "   Rows: $ROWS"
    VERIFICATION_RESULT="success"
else
    echo "❌ Backup verification failed!"
    VERIFICATION_RESULT="failed"
fi

# Clean up
echo "🧹 Cleaning up..."
docker exec -i alpr-db psql -U $POSTGRES_USER -c "DROP DATABASE $VERIFY_DB;"

# Log the result
LOG_ENTRY="$(date +"%Y-%m-%d %H:%M:%S") - $LATEST_BACKUP - $VERIFICATION_RESULT - Tables: $TABLES, Rows: $ROWS"
echo "$LOG_ENTRY" >> "$BACKUP_DIR/verification.log"

echo "📝 Verification result logged to $BACKUP_DIR/verification.log"

if [ "$VERIFICATION_RESULT" != "success" ]; then
    exit 1
fi
