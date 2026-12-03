import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Stethoscope, Search, ChevronLeft, ChevronRight } from 'lucide-react'
import { atencionesService } from '../../services/atencionesService'
import { apiCache } from '../../services/cacheService'
import { useDebounce } from '../../hooks/useDebounce'
import { SkeletonTable } from '../../components/ui/Skeleton'
import type { Consultation } from '../../types'

export default function AtencionesPage() {
  const [consultations, setConsultations] = useState<Consultation[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [filter, setFilter] = useState<string>('')
  const [searchTerm, setSearchTerm] = useState('')
  const [loading, setLoading] = useState(true)
  const limit = 20

  const debouncedSearch = useDebounce(searchTerm, 400)

  const load = async () => {
    setLoading(true)
    const cacheKey = `consultations:${page}:${filter}:${debouncedSearch || ''}`
    const cached = apiCache.get<{ items: Consultation[]; total: number }>(cacheKey)
    if (cached) {
      setConsultations(cached.items)
      setTotal(cached.total)
      setLoading(false)
      return
    }
    try {
      const params: Record<string, unknown> = {}
      if (filter) params.tipo = filter
      if (debouncedSearch.trim()) params.search = debouncedSearch.trim()
      const res = await atencionesService.list(page, limit, params)
      setConsultations(res.items)
      setTotal(res.total)
      apiCache.set(cacheKey, { items: res.items, total: res.total })
    } catch { console.error('Error al cargar atenciones') }
    setLoading(false)
  }

  useEffect(() => { load() }, [page, filter, debouncedSearch])

  const totalPages = Math.ceil(total / limit)

  const typeLabels: Record<string, string> = {
    checkup: 'Control', emergency: 'Emergencia', vaccination: 'Vacunación',
    surgery: 'Cirugía', deworming: 'Desparasitación', other: 'Otro',
  }

  return (
    <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Atenciones</h1>
            <p className="text-gray-500 mt-1">Historial de atenciones veterinarias</p>
          </div>
          <Link to="/veterinaria/nueva-atencion" className="btn-primary px-6 py-3 text-base shadow-lg shadow-primary-600/20 hover:shadow-primary-600/30">
            <Plus size={20} /> Nueva Atención
          </Link>
        </div>

      <div className="flex gap-3 items-center">
        <div className="relative flex-1 max-w-xs">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input className="input pl-9" placeholder="Buscar por mascota..." value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} />
        </div>
        <select className="input w-44" value={filter} onChange={(e) => { setFilter(e.target.value); setPage(1) }}>
          <option value="">Todos los tipos</option>
          {Object.entries(typeLabels).map(([k, v]) => (
            <option key={k} value={k}>{v}</option>
          ))}
        </select>
      </div>

      <div className="card p-0 overflow-hidden">
        {loading ? (
          <SkeletonTable rows={8} cols={6} />
        ) : consultations.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-gray-400">
            <Stethoscope size={48} className="mb-4" />
            <p className="text-lg font-medium">Sin atenciones registradas</p>
            <p className="text-sm mt-1">Crea la primera atención desde el botón "Nueva Atención"</p>
          </div>
        ) : (
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200 bg-gray-50">
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Fecha</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Mascota</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Tipo</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Diagnóstico</th>
                <th className="text-left px-4 py-3 text-xs font-medium text-gray-500 uppercase">Veterinario</th>
                <th className="text-right px-4 py-3 text-xs font-medium text-gray-500 uppercase">Costo</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {consultations.map((c) => (
                <tr key={c.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm text-gray-700">{new Date(c.date).toLocaleDateString('es-CL')}</td>
                  <td className="px-4 py-3">
                    <Link to={`/veterinaria/ficha/${c.pet_id}`} className="text-sm font-medium text-primary-600 hover:text-primary-700">
                      {c.pet_name || c.pet_id.slice(0, 8)}
                    </Link>
                  </td>
                  <td className="px-4 py-3"><span className="badge bg-blue-100 text-blue-700">{typeLabels[c.type] || c.type}</span></td>
                  <td className="px-4 py-3 text-sm text-gray-600 max-w-xs truncate">{c.diagnosis}</td>
                  <td className="px-4 py-3 text-sm text-gray-600">{c.veterinarian_name || '—'}</td>
                  <td className="px-4 py-3 text-sm text-gray-700 text-right">{c.cost ? new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP', maximumFractionDigits: 0 }).format(c.cost) : '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-gray-500">Mostrando {consultations.length} de {total} atenciones</p>
          <div className="flex gap-2">
            <button className="btn-secondary" disabled={page <= 1} onClick={() => setPage((p) => Math.max(1, p - 1))}>
              <ChevronLeft size={16} /> Anterior
            </button>
            <button className="btn-secondary" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>
              Siguiente <ChevronRight size={16} />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
