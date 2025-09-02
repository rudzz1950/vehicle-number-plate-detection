#!/bin/bash

# Exit on error
set -e

# Load environment variables
if [ -f ../.env ]; then
    export $(grep -v '^#' ../.env | xargs)
fi

# Set default values if not set in .env
BACKUP_DIR=${BACKUP_DIR:-"../db_backup"}
KEEP_DAYS=${KEEP_DAYS:-30}
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/alpr_db_${TIMESTAMP}.sql.gz"
LOG_FILE="${BACKUP_DIR}/backup.log"

# Create backup directory if it doesn't exist
mkdir -p "${BACKUP_DIR}"

# Log function
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" | tee -a "${LOG_FILE}"
}

# Check if PostgreSQL is running
if ! docker ps | grep -q alpr-db; then
    log "ERROR: PostgreSQL container is not running!"
    exit 1
fi

log "Starting database backup..."

# Perform the backup
docker exec alpr-db pg_dump -U ${POSTGRES_USER} ${POSTGRES_DB} | gzip > "${BACKUP_FILE}"

# Check if backup was successful
if [ $? -eq 0 ]; then
    BACKUP_SIZE=$(du -h "${BACKUP_FILE}" | cut -f1)
    log "Backup completed successfully: ${BACKUP_FILE} (${BACKUP_SIZE})"
    
    # Clean up old backups
    log "Cleaning up backups older than ${KEEP_DAYS} days..."
    find "${BACKUP_DIR}" -name "alpr_db_*.sql.gz" -type f -mtime +${KEEP_DAYS} -delete -print | while read -r file; do
        log "Deleted old backup: ${file}"
    done
    
    # Sync to remote storage (uncomment and configure as needed)
    # log "Syncing to remote storage..."
    # rclone sync "${BACKUP_DIR}" your-remote:alpr-backups/ 2>&1 | tee -a "${LOG_FILE}"
    
    log "Backup process completed successfully."
else
    log "ERROR: Database backup failed!"
    exit 1
fi
