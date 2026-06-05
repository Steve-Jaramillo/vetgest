import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, PawPrint, Users, Stethoscope,
  Package, FileText, Settings, Shield, LogOut, ChevronLeft,
} from 'lucide-react'
import { useAuthStore } from '../../stores/authStore'
import { useUIStore } from '../../stores/uiStore'
import clsx from 'clsx'

const navigation = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard, roles: ['admin'] },
  { to: '/recepcion/propietarios', label: 'Propietarios', icon: Users, roles: ['admin', 'veterinarian', 'assistant'] },
  { to: '/recepcion/registro', label: 'Registro Rápido', icon: PawPrint, roles: ['admin', 'assistant'] },
  { to: '/veterinaria/atenciones', label: 'Atenciones', icon: Stethoscope, roles: ['admin', 'veterinarian'] },
  { to: '/inventario/productos', label: 'Inventario', icon: Package, roles: ['admin', 'veterinarian'] },
  { to: '/admin/usuarios', label: 'Usuarios', icon: Shield, roles: ['admin'] },
]

export function Sidebar() {
  const { user, logout } = useAuthStore()
  const { sidebarOpen, toggleSidebar } = useUIStore()

  return (
    <aside
      className={clsx(
        'fixed left-0 top-0 z-40 h-screen bg-sidebar-bg transition-all duration-300 flex flex-col',
        sidebarOpen ? 'w-[var(--sidebar-width)]' : 'w-0 -translate-x-full lg:w-16 lg:translate-x-0'
      )}
    >
      <div className="flex items-center justify-between h-16 px-4 border-b border-gray-700">
        <h1 className="text-white font-bold text-lg truncate">VetGest</h1>
        <button onClick={toggleSidebar} className="text-gray-400 hover:text-white lg:hidden">
          <ChevronLeft size={20} />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto py-4 space-y-1 px-3">
        {navigation
          .filter((item) => user && item.roles.includes(user.role))
          .map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                clsx(
                  'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-sidebar-active text-sidebar-text-active'
                    : 'text-sidebar-text hover:bg-sidebar-hover hover:text-white'
                )
              }
            >
              <item.icon size={20} />
              <span className="truncate">{item.label}</span>
            </NavLink>
          ))}
      </nav>

      <div className="border-t border-gray-700 p-3">
        <div className="flex items-center gap-3 px-3 py-2 text-sm text-gray-400">
          <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center text-white text-xs font-bold">
            {user?.full_name?.charAt(0)?.toUpperCase()}
          </div>
          <div className="flex-1 truncate">
            <p className="text-white text-sm font-medium truncate">{user?.full_name}</p>
            <p className="text-xs capitalize">{user?.role?.replace('_', ' ')}</p>
          </div>
        </div>
        <button
          onClick={logout}
          className="flex items-center gap-3 w-full px-3 py-2.5 mt-2 rounded-lg text-sm text-gray-400 hover:text-red-400 hover:bg-sidebar-hover transition-colors"
        >
          <LogOut size={20} />
          <span>Cerrar Sesión</span>
        </button>
      </div>
    </aside>
  )
}
