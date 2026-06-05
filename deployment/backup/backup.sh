#!/bin/bash
# VetGest — Backup Automático
# Programar en cron:
#   0 3 * * * /opt/vetgest/deployment/backup/backup.sh

set -e

BACKUP_DIR="/opt/vetgest/backups"
DB_NAME="vetgest_db"
DB_USER="vetgest"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30
LOG_FILE="/var/log/vetgest-backup.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "Iniciando backup..."

mkdir -p "$BACKUP_DIR"

# Backup PostgreSQL
log "Respaldando base de datos..."
pg_dump -U "$DB_USER" "$DB_NAME" | gzip > "${BACKUP_DIR}/database_${DATE}.sql.gz"
if [ $? -eq 0 ]; then
    log "  ✓ Base de datos respaldada"
else
    log "  ✗ Error en backup de base de datos"
    exit 1
fi

# Backup de archivos subidos
log "Respaldando archivos..."
tar -czf "${BACKUP_DIR}/uploads_${DATE}.tar.gz" -C /opt/vetgest uploads 2>/dev/null || true

# Backup de configuración
tar -czf "${BACKUP_DIR}/config_${DATE}.tar.gz" -C /opt/vetgest .env 2>/dev/null || true

# Limpiar backups antiguos
log "Limpiando backups con más de ${RETENTION_DAYS} días..."
find "$BACKUP_DIR" -name "database_*.sql.gz" -mtime +$RETENTION_DAYS -delete
find "$BACKUP_DIR" -name "uploads_*.tar.gz" -mtime +$RETENTION_DAYS -delete
find "$BACKUP_DIR" -name "config_*.tar.gz" -mtime +$RETENTION_DAYS -delete

# Mantener solo los últimos 7 backups diarios (además de la retención por fecha)
ls -t "$BACKUP_DIR"/database_*.sql.gz | tail -n +8 | xargs -r rm -f

log "Backup completado exitosamente"
log "  Archivo: database_${DATE}.sql.gz"
log "  Tamaño: $(du -h "${BACKUP_DIR}/database_${DATE}.sql.gz" | cut -f1)"

# Opcional: enviar a S3 compatible (descomentar cuando se configure)
# aws s3 sync "$BACKUP_DIR" s3://vetgest-backups/ --delete
