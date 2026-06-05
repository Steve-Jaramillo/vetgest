import { useEffect, useState } from 'react'
import { PawPrint, Users, Stethoscope, AlertTriangle, Calendar, TrendingUp, Activity } from 'lucide-react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { SkeletonGrid, SkeletonCard } from '../components/ui/Skeleton'
import type { DashboardData } from '../types'
import toast from 'react-hot-toast'

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    api.get('/reportes/dashboard').then((res) => setData(res.data)).catch(() => { setError(true); toast.error('Error al cargar dashboard') })
  }, [])

  if (error) {
    return <p className="text-gray-500 text-center py-12">Error al cargar el dashboard. Intenta recargar la página.</p>
  }
  if (!data) {
    return (
      <div className="space-y-8">
        <SkeletonGrid cards={4} />
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <SkeletonCard rows={4} />
          <SkeletonCard rows={4} />
        </div>
      </div>
    )
  }

  const cards = [
    { label: 'Mascotas', value: data.pets.total, sub: `${data.pets.this_month} nuevos este mes`, icon: PawPrint, gradient: 'from-blue-500 to-blue-600', bgLight: 'bg-blue-50' },
    { label: 'Propietarios', value: data.owners.total, sub: 'Registrados en el sistema', icon: Users, gradient: 'from-emerald-500 to-emerald-600', bgLight: 'bg-emerald-50' },
    { label: 'Atenciones', value: data.consultations.total, sub: `${data.consultations.this_month} realizadas este mes`, icon: Activity, gradient: 'from-violet-500 to-violet-600', bgLight: 'bg-violet-50' },
    { label: 'Stock Bajo', value: data.low_stock_items, sub: data.low_stock_items > 0 ? 'Requiere reposición' : 'Sin alertas', icon: AlertTriangle, gradient: data.low_stock_items > 0 ? 'from-red-500 to-red-600' : 'from-gray-400 to-gray-500', bgLight: data.low_stock_items > 0 ? 'bg-red-50' : 'bg-gray-50', alert: data.low_stock_items > 0 },
  ]

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Panel de Administración</h1>
          <p className="text-gray-500 mt-1">Resumen general del sistema veterinario</p>
        </div>
        <div className="flex items-center gap-2 text-sm text-gray-400">
          <Calendar size={16} />
          {new Date().toLocaleDateString('es-CL', { year: 'numeric', month: 'long', day: 'numeric' })}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        {cards.map((card) => (
          <div key={card.label} className={`${card.bgLight} rounded-2xl p-6 border border-transparent hover:shadow-lg transition-all duration-300 cursor-default`}>
            <div className="flex items-center justify-between mb-4">
              <div className={`p-3 rounded-xl bg-gradient-to-br ${card.gradient} text-white shadow-lg`}>
                <card.icon size={22} />
              </div>
              {card.alert && <div className="animate-pulse w-2 h-2 rounded-full bg-red-500" />}
            </div>
            <p className="text-sm font-medium text-gray-500">{card.label}</p>
            <p className={`text-3xl font-bold mt-1 ${card.alert ? 'text-red-600' : 'text-gray-900'}`}>
              {card.value}
            </p>
            <p className="text-xs text-gray-400 mt-1 flex items-center gap-1">
              <TrendingUp size={12} /> {card.sub}
            </p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <div className="flex items-center justify-between mb-5">
            <h3 className="font-semibold text-gray-900">Distribución por Especie</h3>
            <span className="text-xs text-gray-400">{data.pets.total} mascotas</span>
          </div>
          <div className="space-y-4">
            {Object.entries(data.species_distribution).map(([species, count]) => {
              const pct = data.pets.total ? ((count / data.pets.total) * 100).toFixed(1) : '0'
              return (
                <div key={species}>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-sm font-medium text-gray-700 capitalize">{species === 'dog' ? '🐕 Perros' : species === 'cat' ? '🐈 Gatos' : '🐾 Otros'}</span>
                    <span className="text-sm text-gray-500">{count} ({pct}%)</span>
                  </div>
                  <div className="w-full h-3 bg-gray-100 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-primary-500 to-primary-400 rounded-full transition-all duration-500"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        <div className="card">
          <h3 className="font-semibold text-gray-900 mb-5">Accesos Rápidos</h3>
          <div className="grid grid-cols-2 gap-4">
            <Link to="/recepcion/registro" className="flex flex-col items-center gap-2 p-4 bg-gradient-to-br from-blue-50 to-blue-100/50 rounded-xl border border-blue-200 hover:shadow-md hover:border-blue-300 transition-all text-center group">
              <div className="p-3 rounded-xl bg-gradient-to-br from-blue-500 to-blue-600 text-white shadow group-hover:shadow-lg transition-shadow">
                <PawPrint size={22} />
              </div>
              <span className="text-sm font-medium text-blue-800">Registrar Mascota</span>
            </Link>
            <Link to="/veterinaria/nueva-atencion" className="flex flex-col items-center gap-2 p-4 bg-gradient-to-br from-violet-50 to-violet-100/50 rounded-xl border border-violet-200 hover:shadow-md hover:border-violet-300 transition-all text-center group">
              <div className="p-3 rounded-xl bg-gradient-to-br from-violet-500 to-violet-600 text-white shadow group-hover:shadow-lg transition-shadow">
                <Stethoscope size={22} />
              </div>
              <span className="text-sm font-medium text-violet-800">Nueva Atención</span>
            </Link>
            <Link to="/recepcion/propietarios" className="flex flex-col items-center gap-2 p-4 bg-gradient-to-br from-emerald-50 to-emerald-100/50 rounded-xl border border-emerald-200 hover:shadow-md hover:border-emerald-300 transition-all text-center group">
              <div className="p-3 rounded-xl bg-gradient-to-br from-emerald-500 to-emerald-600 text-white shadow group-hover:shadow-lg transition-shadow">
                <Users size={22} />
              </div>
              <span className="text-sm font-medium text-emerald-800">Propietarios</span>
            </Link>
            <Link to="/inventario/productos" className="flex flex-col items-center gap-2 p-4 bg-gradient-to-br from-amber-50 to-amber-100/50 rounded-xl border border-amber-200 hover:shadow-md hover:border-amber-300 transition-all text-center group">
              <div className="p-3 rounded-xl bg-gradient-to-br from-amber-500 to-amber-600 text-white shadow group-hover:shadow-lg transition-shadow">
                <AlertTriangle size={22} />
              </div>
              <span className="text-sm font-medium text-amber-800">Inventario</span>
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}
