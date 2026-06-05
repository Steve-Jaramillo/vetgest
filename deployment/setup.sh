#!/bin/bash
# =============================================================================
# VetGest — setup.sh
# Script interactivo de instalación y configuración inicial
# =============================================================================
set -euo pipefail

# --- Colores ---
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
CYAN='\033[0;36m'; NC='\033[0m'
info()  { echo -e "${CYAN}[INFO]${NC} $1"; }
ok()    { echo -e "${GREEN}[OK]${NC}   $1"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; }

ENV_FILE="${1:-.env}"

# --- Verificar prerequisites ---
check_prereqs() {
    local missing=()
    command -v docker      &>/dev/null || missing+=("docker")
    command -v openssl     &>/dev/null || missing+=("openssl")
    if [[ ${#missing[@]} -gt 0 ]]; then
        error "Missing: ${missing[*]}"
        exit 1
    fi
    ok "All prerequisites found"
}

# --- Generate secure .env ---
generate_env() {
    if [[ -f "$ENV_FILE" ]]; then
        warn "$ENV_FILE exists — skipping generation"
        return
    fi
    info "Generating secure .env..."
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    bash "$SCRIPT_DIR/generate_env.sh" "$ENV_FILE"
}

# --- Ask for DB password ---
configure_database() {
    echo ""
    info "Database Configuration"
    echo "----------------------"
    read -r -p "PostgreSQL password for user 'vetgest': " DB_PASSWORD
    if [[ -z "$DB_PASSWORD" ]]; then
        DB_PASSWORD="vetgest_pass"
        warn "Using default password: $DB_PASSWORD"
    fi
    read -r -p "Database host (default: localhost): " DB_HOST
    DB_HOST="${DB_HOST:-localhost}"
    read -r -p "Database port (default: 5432): " DB_PORT
    DB_PORT="${DB_PORT:-5432}"

    if [[ "$(uname)" == "Darwin" ]]; then
        sed -i '' "s/CHANGE_ME/${DB_PASSWORD}/" "$ENV_FILE"
        sed -i '' "s/localhost:5432/${DB_HOST}:${DB_PORT}/" "$ENV_FILE"
    else
        sed -i "s/CHANGE_ME/${DB_PASSWORD}/" "$ENV_FILE"
        sed -i "s/localhost:5432/${DB_HOST}:${DB_PORT}/" "$ENV_FILE"
    fi
    ok "Database configured"
}

# --- Ask for domain ---
configure_domain() {
    echo ""
    info "Domain Configuration"
    echo "--------------------"
    read -r -p "Production domain (e.g. vetgest.colbun.cl, leave empty for local dev): " DOMAIN
    if [[ -n "$DOMAIN" ]]; then
        if [[ "$(uname)" == "Darwin" ]]; then
            sed -i '' "s|http://localhost:5173|http://localhost:5173,https://${DOMAIN}|" "$ENV_FILE"
        else
            sed -i "s|http://localhost:5173|http://localhost:5173,https://${DOMAIN}|" "$ENV_FILE"
        fi
        ok "Domain set to $DOMAIN"
    fi
}

# --- Docker Compose ---
docker_deploy() {
    echo ""
    info "Docker Deployment"
    echo "-----------------"
    read -r -p "Start services with Docker Compose? (y/N): " START_DOCKER
    if [[ "$START_DOCKER" == "y" || "$START_DOCKER" == "Y" ]]; then
        info "Starting services..."
        docker compose up -d --build
        ok "Services started. Check with 'docker compose ps'"
    fi
}

# --- Main ---
echo ""
echo -e "${CYAN}╔══════════════════════════════════╗${NC}"
echo -e "${CYAN}║      VetGest — Setup Wizard      ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════╝${NC}"
echo ""

check_prereqs
generate_env
configure_database
configure_domain
docker_deploy

echo ""
echo -e "${GREEN}╔══════════════════════════════════╗${NC}"
echo -e "${GREEN}║     Setup completed!             ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════╝${NC}"
echo ""
echo "  Frontend: http://localhost:5173"
echo "  API:      http://localhost:8000/api"
echo "  Docs:     http://localhost:8000/docs"
echo ""
echo "  Default admin: admin@vetgest.cl / Admin123!"
echo ""
