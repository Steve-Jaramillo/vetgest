#!/bin/bash
# =============================================================================
# VetGest — generate_env.sh
# Genera archivo .env con SECRET_KEY aleatoria
# =============================================================================
set -euo pipefail

ENV_FILE="${1:-.env}"

generate_secret_key() {
    if command -v openssl &>/dev/null; then
        openssl rand -base64 48 | tr -d '\n' | head -c 64
    elif command -v python3 &>/dev/null; then
        python3 -c "import secrets; print(secrets.token_hex(32), end='')"
    else
        echo "ERROR: need openssl or python3" >&2
        exit 1
    fi
}

if [[ -f "$ENV_FILE" ]]; then
    echo "⚠  $ENV_FILE already exists. Overwrite? [y/N]"
    read -r resp
    if [[ "$resp" != "y" && "$resp" != "Y" ]]; then
        echo "Aborted."
        exit 1
    fi
fi

SECRET_KEY=$(generate_secret_key)

cat > "$ENV_FILE" <<EOF
# VetGest — Variables de Entorno
# Generado por generate_env.sh el $(date '+%Y-%m-%d %H:%M:%S')

# App
APP_NAME=VetGest
APP_VERSION=1.0.0
DEBUG=false
SECRET_KEY=${SECRET_KEY}
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ALGORITHM=HS256

# Database
DATABASE_URL=postgresql+asyncpg://vetgest:CHANGE_ME@localhost:5432/vetgest_db
DATABASE_URL_SYNC=postgresql://vetgest:CHANGE_ME@localhost:5432/vetgest_db

# CORS
CORS_ORIGINS=http://localhost:5173

# File Uploads
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=5242880

# Backup
BACKUP_DIR=./backups
BACKUP_RETENTION_DAYS=30
EOF

echo "✅  $ENV_FILE generated successfully"
echo ""
echo "⚠  IMPORTANT: Edit $ENV_FILE and set:"
echo "   - DATABASE_URL credentials"
echo "   - CORS_ORIGINS for production"
echo ""
echo "🔑  SECRET_KEY: ${SECRET_KEY:0:16}... (${#SECRET_KEY} chars)"
