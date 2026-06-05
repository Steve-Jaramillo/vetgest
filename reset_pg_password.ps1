# 1. Iniciar PostgreSQL (requiere admin)
net start postgresql-x64-18

# 2. Conectar y cambiar contraseña (sin contraseña porque pusimos "trust")
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -c "ALTER USER postgres PASSWORD 'postgres';"

Write-Output "Contraseña cambiada a: postgres"

# 3. Detener PostgreSQL
net stop postgresql-x64-18
