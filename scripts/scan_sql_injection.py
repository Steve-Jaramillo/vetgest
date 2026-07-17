import os
import re
import sys

def scan_project(directory):
    sqli_pattern = re.compile(r'\.execute\(\s*f["\'].*?\{.*?\}', re.IGNORECASE)
    db_conn_pattern = re.compile(r'(postgresql|postgres|mysql|sqlite)://[a-zA-Z0-9]+:[^@]+@[^/]+', re.IGNORECASE)

    issues = []

    for root, dirs, files in os.walk(directory):
        # EXCLUSIÓN: Ignorar carpetas virtuales
        if '.venv' in root or 'venv' in root:
            continue
            
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        for i, line in enumerate(f, 1):
                            if sqli_pattern.search(line):
                                issues.append({'file': file_path, 'line': i, 'type': 'SQLi (f-string en execute)', 'snippet': line.strip()})
                            if db_conn_pattern.search(line):
                                issues.append({'file': file_path, 'line': i, 'type': 'Credenciales expuestas', 'snippet': line.strip()})
                except Exception as e:
                    pass # Silenciar errores de lectura
    return issues

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    print(f"🔍 Escaneando solo código fuente en: {path}...")
    resultados = scan_project(path)
    
    if not resultados:
        print("✅ ¡Escaneo completado! No se encontraron problemas en tu código fuente.")
    else:
        print(f"⚠️ Se encontraron {len(resultados)} posibles problemas:")
        for res in resultados:
            print(f"-> {res['type']} en {res['file']} (Línea {res['line']})")
            print(f"   Código: {res['snippet']}\n")