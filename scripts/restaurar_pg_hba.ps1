Copy-Item -Path "C:\Program Files\PostgreSQL\18\data\pg_hba.conf.backup" -Destination "C:\Program Files\PostgreSQL\18\data\pg_hba.conf" -Force
net start postgresql-x64-18
Write-Output "pg_hba.conf restaurado y PostgreSQL iniciado"
