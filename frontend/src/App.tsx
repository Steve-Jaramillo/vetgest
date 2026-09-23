import { lazy, Suspense, useEffect } from 'react'
import { ErrorBoundary } from './components/ui/ErrorBoundary'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { useAuthStore } from './stores/authStore'
import { RootLayout } from './components/Layout/RootLayout'
import { roleHome, ROLES } from './constants'

const LoginPage = lazy(() => import('./pages/LoginPage'))
const DashboardPage = lazy(() => import('./pages/DashboardPage'))
const UsuariosPage = lazy(() => import('./pages/admin/UsuariosPage'))
const RegistroAtomicoPage = lazy(() => import('./pages/recepcion/RegistroAtomicoPage'))
const PropietariosPage = lazy(() => import('./pages/recepcion/PropietariosPage'))
const FichaClinicaPage = lazy(() => import('./pages/veterinaria/FichaClinicaPage'))
const AtencionesPage = lazy(() => import('./pages/veterinaria/AtencionesPage'))
const NuevaAtencionPage = lazy(() => import('./pages/veterinaria/NuevaAtencionPage'))
const ProductosPage = lazy(() => import('./pages/inventario/ProductosPage'))

function SuspenseFallback() {
  return (
    <div className="flex items-center justify-center min-h-[50vh]">
      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
    </div>
  )
}

function AuthGuard({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isInitialized } = useAuthStore()
  if (!isInitialized) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
      </div>
    )
  }
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <>{children}</>
}

function HomeRedirect() {
  const { user } = useAuthStore()
  return <Navigate to={roleHome[user?.role || ''] || '/login'} replace />
}

function RoleGuard({ roles, children }: { roles: readonly string[]; children: React.ReactNode }) {
  const { user } = useAuthStore()
  if (!user || !roles.includes(user.role)) {
    return <Navigate to={roleHome[user?.role || ''] || '/login'} replace />
  }
  return <>{children}</>
}

export default function App() {
  const initialize = useAuthStore((s) => s.initialize)

  useEffect(() => {
    initialize()
  }, [initialize])

  return (
    <BrowserRouter>
      <Toaster position="top-right" toastOptions={{ duration: 3000 }} />
      <ErrorBoundary>
        <Suspense fallback={<SuspenseFallback />}>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route
            element={
              <AuthGuard>
                <RootLayout />
              </AuthGuard>
            }
          >
            <Route path="/dashboard" element={<RoleGuard roles={ROLES.ADMIN}><DashboardPage /></RoleGuard>} />
            <Route path="/admin/usuarios" element={<RoleGuard roles={ROLES.ADMIN}><UsuariosPage /></RoleGuard>} />
            <Route path="/recepcion/registro" element={<RoleGuard roles={ROLES.ADMIN_ASST}><RegistroAtomicoPage /></RoleGuard>} />
            <Route path="/recepcion/propietarios" element={<RoleGuard roles={ROLES.ALL}><PropietariosPage /></RoleGuard>} />
            <Route path="/veterinaria/atenciones" element={<RoleGuard roles={ROLES.ADMIN_VET}><AtencionesPage /></RoleGuard>} />
            <Route path="/veterinaria/ficha/:id" element={<RoleGuard roles={ROLES.ADMIN_VET}><FichaClinicaPage /></RoleGuard>} />
            <Route path="/veterinaria/nueva-atencion" element={<RoleGuard roles={ROLES.ADMIN_VET}><NuevaAtencionPage /></RoleGuard>} />
            <Route path="/inventario/productos" element={<RoleGuard roles={ROLES.ADMIN_VET}><ProductosPage /></RoleGuard>} />
            <Route path="/" element={<HomeRedirect />} />
            <Route path="*" element={<HomeRedirect />} />
          </Route>
        </Routes>
      </Suspense>
      </ErrorBoundary>
    </BrowserRouter>
  )
}
