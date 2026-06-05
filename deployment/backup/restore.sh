#!/bin/bash
# =============================================================================
# VetGest — restore.sh
# Restaura backup generado por backup.sh
# Uso: sudo ./restore.sh /ruta/al/backup_20260401_030000.sql.gz
# =============================================================================
set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <backup-file.sql.gz>" >&2
    echo "       $0 database_20260401_030000.sql.gz" >&2
    exit 1
fi

BACKUP_FILE="$1"
DB_NAME="${DB_NAME:-vetgest_db}"
DB_USER="${DB_USER:-vetgest}"

if [[ ! -f "$BACKUP_FILE" ]]; then
    echo "ERROR: File not found: $BACKUP_FILE" >&2
    exit 1
fi

echo "⚠  WARNING: This will DESTROY the current '$DB_NAME' database!"
echo ""
read -r -p "Are you sure? Type 'yes' to confirm: " confirm
if [[ "$confirm" != "yes" ]]; then
    echo "Aborted."
    exit 1
fi

echo "Restoring $BACKUP_FILE ..."

if [[ "$BACKUP_FILE" == *.gz ]]; then
    gunzip -c "$BACKUP_FILE" | pg_restore -U "$DB_USER" -d "$DB_NAME" --clean --if-exists
else
    pg_restore -U "$DB_USER" -d "$DB_NAME" --clean --if-exists < "$BACKUP_FILE"
fi

echo "✅  Restore completed successfully"
