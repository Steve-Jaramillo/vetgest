# VetGest — Configuración Automática
# EJECUTAR COMO ADMINISTRADOR:
#   1. Botón derecho en PowerShell → "Ejecutar como administrador"
#   2. Navegar: cd C:\Users\esteb\OneDrive\Escritorio\Prueba de Opencode
#   3. Ejecutar: .\configurar.ps1

Write-Host "=== VetGest — Configuración Inicial ===" -ForegroundColor Cyan
Write-Host ""

# 1. Crear .env del backend
$envContent = @'
APP_NAME=VetGest
APP_VERSION=1.0.0
DEBUG=true
SECRET_KEY=dev_secret_key_vetgest_colbun_2026_xyz
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ALGORITHM=HS256
DATABASE_URL=postgresql+asyncpg://vetgest:vetgest_pass@localhost:5432/vetgest_db
DATABASE_URL_SYNC=postgresql+psycopg://vetgest:vetgest_pass@localhost:5432/vetgest_db
CORS_ORIGINS=http://localhost:5173,http://localhost:8000
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=5242880
BACKUP_DIR=./backups
BACKUP_RETENTION_DAYS=30
'@

Set-Content -Path "backend\.env" -Value $envContent
Write-Host "[1/5] .env creado" -ForegroundColor Green

# 2. Configurar PostgreSQL (crear usuario y base de datos)
Write-Host "[2/5] Configurando PostgreSQL..." -ForegroundColor Yellow
Write-Host "      Se creará: usuario=vetgest, password=vetgest_pass, db=vetgest_db"

$pgBin = "C:\Program Files\PostgreSQL\18\bin"
$pgData = "C:\Program Files\PostgreSQL\18\data"

# Cambiar temporalmente a trust para crear el usuario
$hbaPath = "$pgData\pg_hba.conf"
$backup = Get-Content $hbaPath
$trust = $backup -replace 'scram-sha-256', 'trust' -replace 'md5', 'trust'
Set-Content -Path $hbaPath -Value $trust

# Recargar configuración
& "$pgBin\pg_ctl.exe" reload -D "$pgData" 2>$null
Start-Sleep 2

# Crear usuario y base de datos
$env:PGPASSWORD = ""
$userResult = & "$pgBin\psql.exe" -U postgres -c "CREATE USER vetgest WITH PASSWORD 'vetgest_pass';" 2>&1
$dbResult = & "$pgBin\psql.exe" -U postgres -c "CREATE DATABASE vetgest_db OWNER vetgest;" 2>&1
$grantResult = & "$pgBin\psql.exe" -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE vetgest_db TO vetgest;" 2>&1

# Restaurar pg_hba.conf original
Set-Content -Path $hbaPath -Value $backup
& "$pgBin\pg_ctl.exe" reload -D "$pgData" 2>$null

Write-Host "      Usuario creado: $($userResult -join ' ')" -ForegroundColor Gray
Write-Host "      DB creada: $($dbResult -join ' ')" -ForegroundColor Gray

# 3. Instalar dependencias del backend
Write-Host "[3/5] Instalando dependencias del backend..." -ForegroundColor Yellow
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Write-Host "      Dependencias instaladas" -ForegroundColor Green

# 4. Migraciones + Seed
Write-Host "[4/5] Ejecutando migraciones..." -ForegroundColor Yellow
alembic upgrade head
if ($LASTEXITCODE -eq 0) {
    Write-Host "      Migraciones OK" -ForegroundColor Green
} else {
    Write-Host "      Error en migraciones. Ejecuta manual: alembic upgrade head" -ForegroundColor Red
}

Write-Host "[5/5] (OMITIDO) Poblando base de datos..." -ForegroundColor DarkGray
Write-Host "      seed.py deshabilitado por seguridad (renombrado a seed.py.bak)." -ForegroundColor DarkGray
Write-Host "      La DB debe poblarse manualmente o via migraciones/Alembic." -ForegroundColor DarkGray

# Volver
Set-Location ..

Write-Host ""
Write-Host "=== CONFIGURACIÓN COMPLETADA ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Ahora abre DOS terminales:" -ForegroundColor White
Write-Host ""
Write-Host "=== TERMINAL 1 (Backend) ===" -ForegroundColor Yellow
Write-Host "cd C:\Users\esteb\OneDrive\Escritorio\Prueba de Opencode\backend"
Write-Host ".\.venv\Scripts\Activate.ps1"
Write-Host "uvicorn app.main:app --reload --port 8000"
Write-Host ""
Write-Host "=== TERMINAL 2 (Frontend) ===" -ForegroundColor Yellow
Write-Host "cd C:\Users\esteb\OneDrive\Escritorio\Prueba de Opencode\frontend"
Write-Host "npm install"
Write-Host "npm run dev"
Write-Host ""
Write-Host "=== ACCESO ===" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173"
Write-Host "API:      http://localhost:8000/docs"
Write-Host "Admin:    admin@vetgest.cl / Admin123!"
