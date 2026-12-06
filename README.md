# 🐾 VetGest — Sistema de Gestión Veterinaria

**VetGest** es un sistema web Full-Stack (MVP) diseñado para la gestión integral de clínicas veterinarias. Permite administrar dueños, fichas clínicas de mascotas, inventario de medicamentos con alertas de stock y la emisión de recetas en formato PDF.

## 🚀 Demo en Vivo
- **Aplicación Web:** [https://vetgest-ebon.vercel.app](https://vetgest-ebon.vercel.app)
- **Documentación API (Swagger):** [https://vetgest-backend.onrender.com/docs](https://vetgest-backend.onrender.com/docs)

**Credenciales de prueba:**
- **Email:** `demo@vetgest.cl`
- **Contraseña:** `Demo1234!`
*(Nota: El backend está alojado en el plan gratuito de Render. Si la app demora unos segundos en cargar, es porque el servidor está "despertando".)*

## 🛠️ Stack Tecnológico
- **Backend:** Python 3.12+, FastAPI, SQLAlchemy 2.0 (Async), PostgreSQL, Alembic, JWT, Bcrypt.
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Zustand, Axios.
- **Despliegue:** Vercel (Frontend), Render (Backend), Neon (Base de Datos).

## ✨ Características Principales
- **Arquitectura Limpia:** Separación de responsabilidades en capas (`api` → `services` → `crud` → `models`).
- **Seguridad:** Autenticación JWT (Access/Refresh tokens) y control de acceso basado en roles (Admin, Veterinario, Recepcionista).
- **Transacciones Atómicas:** Registro simultáneo de Dueño+Mascota y descuento de stock en tiempo real al crear una atención.
- **Generación de PDF:** Emisión de recetas veterinarias profesionales con folio único.
- **Testing:** 94 pruebas automatizadas (81 Backend con Pytest, 13 Frontend con Vitest).

## ⚙️ Instalación Local
```bash
# Clonar repositorio
git clone https://github.com/Steve-Jaramillo/vetgest.git

# Backend
cd backend
python -m venv .venv
source .venv/bin/activate # En Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Configurar variables de entorno (.env) y ejecutar:
alembic upgrade head
uvicorn app.main:app --reload

# Frontend
cd ../frontend
npm install
npm run dev