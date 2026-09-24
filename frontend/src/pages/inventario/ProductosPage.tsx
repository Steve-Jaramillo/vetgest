import { useEffect, useState } from 'react'
import { Plus, Package, AlertTriangle, Clock } from 'lucide-react'
import { inventarioService } from '../../services/inventarioService'
import { SkeletonTable } from '../../components/ui/Skeleton'
import Modal from '../../components/ui/Modal'
import type { Product } from '../../types'
import toast from 'react-hot-toast'

export default function ProductosPage() {
  const [products, setProducts] = useState<Product[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [filter, setFilter] = useState<'all' | 'low' | 'expired'>('all')
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [showMovement, setShowMovement] = useState<{ productId: string; name: string } | null>(null)
  const [moveMode, setMoveMode] = useState<'in' | 'out' | null>(null)
  const [moveQty, setMoveQty] = useState('')
  const [form, setForm] = useState({ name: '', category: 'medicine', quantity: 0, unit: 'dosis', minimum_stock: 5, batch_number: '', supplier: '', notes: '' })
  const [statsData, setStatsData] = useState<{ total: number; low_stock: number; expired: number } | null>(null)

  const load = async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = { page, limit: 20 }
      if (filter === 'low') params.low_stock = true
      if (filter === 'expired') params.expired = true
      const [res, stats] = await Promise.all([
        inventarioService.list(page, 20, params),
        inventarioService.getStats(),
      ])
      setProducts(res.items)
      setTotal(res.total)
      setStatsData(stats)
    } catch { toast.error('Error al cargar inventario') }
    setLoading(false)
  }

  useEffect(() => { load() }, [page, filter])

  const handleCreate = async () => {
    try {
      await inventarioService.create(form)
      toast.success('Producto creado')
      setShowModal(false)
      setForm({ name: '', category: 'medicine', quantity: 0, unit: 'dosis', minimum_stock: 5, batch_number: '', supplier: '', notes: '' })
      load()
    } catch { toast.error('Error al crear') }
  }

  const closeMovement = () => {
    setShowMovement(null)
    setMoveMode(null)
    setMoveQty('')
  }

  const handleMoveSubmit = () => {
    if (!moveMode) return
    const qty = parseInt(moveQty, 10)
    if (!Number.isInteger(qty) || qty <= 0) {
      toast.error('Ingresa una cantidad entera positiva')
      return
    }
    handleMovement(moveMode, qty, moveMode === 'in' ? 'Ingreso manual' : 'Salida manual')
  }

  const handleMovement = async (type: string, quantity: number, reason: string) => {
    if (!showMovement) return
    const actualQty = type === 'expired'
      ? (products.find((p) => p.id === showMovement.productId)?.quantity ?? 1)
      : quantity
    if (actualQty <= 0) {
      toast('El producto no tiene stock que descartar', { icon: 'ℹ️' })
      return
    }
    try {
      await inventarioService.createMovement(showMovement.productId, { type, quantity: actualQty, reason })
      toast.success('Movimiento registrado')
      closeMovement()
      load()
    } catch { toast.error('Error al registrar') }
  }

  const stats = [
    { label: 'Total Productos', value: statsData?.total ?? total, icon: Package, color: 'text-blue-600 bg-blue-100' },
    { label: 'Stock Bajo', value: statsData?.low_stock ?? 0, icon: AlertTriangle, color: 'text-amber-600 bg-amber-100' },
    { label: 'Vencidos', value: statsData?.expired ?? 0, icon: Clock, color: 'text-red-600 bg-red-100' },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Inventario</h1>
          <p className="text-gray-500 mt-1">{total} productos registrados</p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary">
          <Plus size={18} /> Nuevo Producto
        </button>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {stats.map((s) => (
          <div key={s.label} className="card flex items-center gap-3">
            <div className={`p-2 rounded-lg ${s.color}`}><s.icon size={20} /></div>
            <div>
              <p className="text-xs text-gray-500">{s.label}</p>
              <p className="text-lg font-bold">{s.value}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="flex gap-2">
        {(['all', 'low', 'expired'] as const).map((f) => (
          <button key={f} onClick={() => { setFilter(f); setPage(1) }}
            className={`btn-sm ${filter === f ? 'btn-primary' : 'btn-secondary'}`}>
            {f === 'all' ? 'Todos' : f === 'low' ? 'Stock Bajo' : 'Vencidos'}
          </button>
        ))}
      </div>

      <div className="card overflow-hidden p-0">
        {loading ? (
          <SkeletonTable rows={5} cols={6} />
        ) : (<>
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left px-4 py-3 font-medium text-gray-500">Nombre</th>
              <th className="text-left px-4 py-3 font-medium text-gray-500">Categoría</th>
              <th className="text-left px-4 py-3 font-medium text-gray-500">Stock</th>
              <th className="text-left px-4 py-3 font-medium text-gray-500">Mínimo</th>
              <th className="text-left px-4 py-3 font-medium text-gray-500">Lote</th>
              <th className="text-right px-4 py-3 font-medium text-gray-500">Acción</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {products.map((p) => (
              <tr key={p.id} className={`hover:bg-gray-50 ${p.is_low_stock ? 'bg-amber-50' : ''} ${p.is_expired ? 'bg-red-50' : ''}`}>
                <td className="px-4 py-3 font-medium">{p.name}</td>
                <td className="px-4 py-3">
                  <span className="badge bg-gray-100 text-gray-600 capitalize">{p.category}</span>
                </td>
                <td className="px-4 py-3">
                  <span className={`font-medium ${p.quantity <= 0 ? 'text-red-600' : ''}`}>
                    {p.quantity} {p.unit}
                  </span>
                </td>
                <td className="px-4 py-3">{p.minimum_stock}</td>
                <td className="px-4 py-3 text-gray-500">{p.batch_number || '—'}</td>
                <td className="px-4 py-3 text-right">
                  <button onClick={() => setShowMovement({ productId: p.id, name: p.name })} className="btn-sm btn-secondary">
                    Movimiento
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        </>)}
      </div>

      <Modal open={showModal} onClose={() => setShowModal(false)} title="Nuevo Producto">
            <div className="space-y-3">
              <div><label className="label">Nombre</label><input className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
              <div className="grid grid-cols-2 gap-3">
                <div><label className="label">Categoría</label>
                  <select className="input" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                    <option value="vaccine">Vacuna</option><option value="medicine">Medicamento</option>
                    <option value="supply">Insumo</option><option value="equipment">Equipo</option>
                  </select>
                </div>
                <div><label className="label">Unidad</label>
                  <select className="input" value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })}>
                    <option value="dosis">Dosis</option><option value="ml">ML</option>
                    <option value="unidades">Unidades</option><option value="frascos">Frascos</option>
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div><label className="label">Cantidad Inicial</label><input type="number" className="input" value={form.quantity} onChange={(e) => setForm({ ...form, quantity: parseInt(e.target.value) || 0 })} /></div>
                <div><label className="label">Stock Mínimo</label><input type="number" className="input" value={form.minimum_stock} onChange={(e) => setForm({ ...form, minimum_stock: parseInt(e.target.value) || 5 })} /></div>
              </div>
              <div><label className="label">N° Lote</label><input className="input" value={form.batch_number} onChange={(e) => setForm({ ...form, batch_number: e.target.value })} /></div>
              <div><label className="label">Proveedor</label><input className="input" value={form.supplier} onChange={(e) => setForm({ ...form, supplier: e.target.value })} /></div>
              <div className="flex justify-end gap-3 pt-2">
                <button onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button onClick={handleCreate} className="btn-primary">Crear</button>
              </div>
            </div>
      </Modal>

      <Modal open={!!showMovement} onClose={closeMovement} title={showMovement ? `Movimiento: ${showMovement.name}` : ''} size="sm">
            {!moveMode ? (
              <>
                <p className="text-sm text-gray-500 mb-4">Selecciona el tipo de movimiento</p>
                <div className="space-y-3">
                  <button onClick={() => { setMoveMode('in'); setMoveQty('') }} className="btn-primary w-full">+ Agregar stock</button>
                  <button onClick={() => { setMoveMode('out'); setMoveQty('') }} className="btn-secondary w-full">- Quitar stock</button>
                  <button onClick={() => handleMovement('expired', 1, 'Producto vencido')} className="btn-danger w-full">Marcar como Vencido</button>
                  <button onClick={closeMovement} className="btn-secondary w-full">Cancelar</button>
                </div>
              </>
            ) : (
              <>
                <p className="text-sm text-gray-500 mb-4">
                  {moveMode === 'in' ? 'Agregar stock' : 'Quitar stock'} — <span className="font-medium">{showMovement?.name}</span>
                </p>
                <div className="space-y-3">
                  <div>
                    <label className="label">Cantidad</label>
                    <input
                      type="number"
                      min={1}
                      step={1}
                      className="input"
                      placeholder="Cantidad a mover"
                      value={moveQty}
                      autoFocus
                      onChange={(e) => setMoveQty(e.target.value)}
                      onKeyDown={(e) => { if (e.key === 'Enter') handleMoveSubmit() }}
                    />
                  </div>
                  <button onClick={handleMoveSubmit} className="btn-primary w-full">Confirmar movimiento</button>
                  <button onClick={() => setMoveMode(null)} className="btn-secondary w-full">Volver</button>
                  <button onClick={closeMovement} className="btn-secondary w-full">Cancelar</button>
                </div>
              </>
            )}
      </Modal>
    </div>
  )
}
