import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Search, Eye, Pencil, Trash2, Plus, PawPrint, Stethoscope } from 'lucide-react'
import { mascotasService } from '../../services/mascotasService'
import { apiCache } from '../../services/cacheService'
import { useDebounce } from '../../hooks/useDebounce'
import { SkeletonTable } from '../../components/ui/Skeleton'
import { FieldError } from '../../hooks/useFormValidation.tsx'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import type { Owner, Pet } from '../../types'
import toast from 'react-hot-toast'
import { useAuthStore } from '../../stores/authStore'

export default function PropietariosPage() {
  const { user } = useAuthStore()
  const isAdmin = user?.role === 'admin'
  const [owners, setOwners] = useState<Owner[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [editingOwner, setEditingOwner] = useState<Owner | null>(null)
  const [editForm, setEditForm] = useState({ full_name: '', rut: '', phone: '', email: '', address_street: '', address_number: '', address_sector: '' })
  const [editErrors, setEditErrors] = useState<Record<string, string>>({})
  const [saving, setSaving] = useState(false)
  const [petsModal, setPetsModal] = useState<{ owner: Owner; pets: Pet[]; loading: boolean } | null>(null)
  const debouncedSearch = useDebounce(search, 400)

  const load = async () => {
    setLoading(true)
    const cacheKey = `owners:${page}:${debouncedSearch || ''}`
    const cached = apiCache.get<{ items: Owner[]; total: number }>(cacheKey)
    if (cached) {
      setOwners(cached.items)
      setTotal(cached.total)
      setLoading(false)
      return
    }
    try {
      const res = await mascotasService.listOwners(page, 20, debouncedSearch || undefined)
      setOwners(res.items)
      setTotal(res.total)
      apiCache.set(cacheKey, { items: res.items, total: res.total })
    } catch { console.error('Error al cargar propietarios') }
    setLoading(false)
  }

  useEffect(() => { load() }, [page, debouncedSearch])

  const handleDelete = async (id: string, name: string) => {
    if (!confirm(`¿Eliminar a ${name}?`)) return
    try { await mascotasService.deleteOwner(id); toast.success('Eliminado'); load() }
    catch { toast.error('Error al eliminar') }
  }

  const openEdit = (o: Owner) => {
    setEditingOwner(o)
    setEditForm({
      full_name: o.full_name, rut: o.rut, phone: o.phone, email: o.email || '',
      address_street: o.address_street, address_number: o.address_number, address_sector: o.address_sector,
    })
  }

  const handleSaveEdit = async () => {
    if (!editingOwner) return
    const errs: Record<string, string> = {}
    if (!editForm.full_name.trim()) errs.full_name = 'Nombre requerido'
    if (!editForm.rut.trim()) errs.rut = 'RUT requerido'
    if (!editForm.phone.trim()) errs.phone = 'Teléfono requerido'
    setEditErrors(errs)
    if (Object.keys(errs).length > 0) return
    setSaving(true)
    try {
      await mascotasService.updateOwner(editingOwner.id, { ...editForm, email: editForm.email || undefined, rut: editForm.rut || undefined })
      toast.success('Dueño actualizado')
      setEditingOwner(null)
      apiCache.clear('owners:')
      load()
    } catch (err) { console.error(err); toast.error('Error al actualizar') }
    setSaving(false)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dueños</h1>
          <p className="text-gray-500 mt-1">{total} registrados</p>
        </div>
        <Link to="/recepcion/registro" className="btn-primary px-6 py-3 text-base shadow-lg shadow-primary-600/20 hover:shadow-primary-600/30">
          <Plus size={20} />
          Nuevo Dueño
        </Link>
      </div>

      <div className="card">
        <div className="relative mb-4">
          <Search className="absolute left-3 top-2.5 text-gray-400" size={18} />
          <input
            className="input pl-10"
            placeholder="Buscar por nombre, RUT o teléfono..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        {loading ? (
          <SkeletonTable rows={5} cols={5} />
        ) : (<>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left px-4 py-3 font-medium text-gray-500">Nombre</th>
                <th className="text-left px-4 py-3 font-medium text-gray-500">RUT</th>
                <th className="text-left px-4 py-3 font-medium text-gray-500">Teléfono</th>
                <th className="text-left px-4 py-3 font-medium text-gray-500">Dirección</th>
                <th className="text-right px-4 py-3 font-medium text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {owners.map((o) => (
                <tr key={o.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium">{o.full_name}</td>
                  <td className="px-4 py-3 text-gray-500">{o.rut}</td>
                  <td className="px-4 py-3 text-gray-500">{o.phone}</td>
                  <td className="px-4 py-3 text-gray-500">{o.address_street} {o.address_number}, {o.address_sector}</td>
                  <td className="px-4 py-3 text-right">
                    <button onClick={() => { setPetsModal({ owner: o, pets: [], loading: true }); mascotasService.getOwnerPets(o.id, 1, 50).then(r => setPetsModal(prev => prev ? { ...prev, pets: r.items, loading: false } : null)).catch(() => { setPetsModal(prev => prev ? { ...prev, loading: false } : null); toast.error('Error al cargar mascotas') }) }} className="btn btn-sm btn-secondary mr-1" title="Ver mascotas"><Eye size={16} /></button>
                    <button onClick={() => openEdit(o)} className="btn btn-sm btn-secondary mr-1" title="Editar"><Pencil size={16} /></button>
                    {isAdmin && (
                      <button onClick={() => handleDelete(o.id, o.full_name)} className="btn btn-sm btn-danger" title="Eliminar"><Trash2 size={16} /></button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <Pagination page={page} total={total} limit={20} onChange={setPage} />
        </>)}
      </div>

      <Modal open={!!petsModal} onClose={() => setPetsModal(null)} title={petsModal ? `Mascotas de ${petsModal.owner.full_name}` : ''} size="lg">
        {petsModal?.loading ? (
          <div className="flex justify-center py-8"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" /></div>
        ) : petsModal && petsModal.pets.length === 0 ? (
          <p className="text-gray-400 text-center py-8">Este propietario no tiene mascotas registradas</p>
        ) : (
          <div className="space-y-2 max-h-80 overflow-y-auto">
            {petsModal?.pets.map((p) => (
              <div key={p.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center text-primary-700 font-bold text-sm">{p.name.charAt(0).toUpperCase()}</div>
                  <div>
                    <p className="font-medium text-sm text-gray-900">{p.name}</p>
                    <p className="text-xs text-gray-500">{p.species === 'dog' ? 'Perro' : p.species === 'cat' ? 'Gato' : 'Otro'}{p.breed ? ` · ${p.breed}` : ''}{p.microchip_id ? ` · Chip: ${p.microchip_id}` : ''}</p>
                  </div>
                </div>
                <Link to={`/veterinaria/nueva-atencion?pet_id=${p.id}`} className="btn-sm btn-secondary" title="Nueva Atención"><Stethoscope size={14} /></Link>
              </div>
            ))}
          </div>
        )}
        {petsModal && (
          <div className="mt-4 pt-4 border-t flex justify-end">
            <Link to={`/recepcion/registro?owner_id=${petsModal.owner.id}`} className="btn-primary text-sm" onClick={() => setPetsModal(null)}>
              <PawPrint size={16} /> Registrar Nueva Mascota
            </Link>
          </div>
        )}
      </Modal>

      <Modal open={!!editingOwner} onClose={() => setEditingOwner(null)} title="Editar Dueño" size="lg">
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div className="col-span-2">
                  <label className="label">Nombre Completo <span className="text-red-500">*</span></label>
                  <input className={`input ${editErrors.full_name ? 'border-red-400' : ''}`} value={editForm.full_name} onChange={(e) => { setEditForm({ ...editForm, full_name: e.target.value }); setEditErrors((p) => { const n = { ...p }; delete n.full_name; return n }) }} />
                  <FieldError message={editErrors.full_name} />
                </div>
                <div>
                  <label className="label">RUT <span className="text-red-500">*</span></label>
                  <input className={`input ${editErrors.rut ? 'border-red-400' : ''}`} value={editForm.rut} onChange={(e) => { setEditForm({ ...editForm, rut: e.target.value }); setEditErrors((p) => { const n = { ...p }; delete n.rut; return n }) }} />
                  <FieldError message={editErrors.rut} />
                </div>
                <div>
                  <label className="label">Teléfono <span className="text-red-500">*</span></label>
                  <input className={`input ${editErrors.phone ? 'border-red-400' : ''}`} value={editForm.phone} onChange={(e) => { setEditForm({ ...editForm, phone: e.target.value }); setEditErrors((p) => { const n = { ...p }; delete n.phone; return n }) }} />
                  <FieldError message={editErrors.phone} />
                </div>
                <div className="col-span-2">
                  <label className="label">Email</label>
                  <input className="input" value={editForm.email} onChange={(e) => setEditForm({ ...editForm, email: e.target.value })} />
                </div>
                <div className="col-span-2">
                  <label className="label">Calle</label>
                  <input className="input" value={editForm.address_street} onChange={(e) => setEditForm({ ...editForm, address_street: e.target.value })} />
                </div>
                <div>
                  <label className="label">Número</label>
                  <input className="input" value={editForm.address_number} onChange={(e) => setEditForm({ ...editForm, address_number: e.target.value })} />
                </div>
                <div>
                  <label className="label">Sector</label>
                  <input className="input" value={editForm.address_sector} onChange={(e) => setEditForm({ ...editForm, address_sector: e.target.value })} />
                </div>
              </div>
              <div className="flex justify-end gap-3 pt-2">
                <button onClick={() => setEditingOwner(null)} className="btn-secondary">Cancelar</button>
                <button onClick={handleSaveEdit} disabled={saving} className="btn-primary">{saving ? 'Guardando...' : 'Guardar Cambios'}</button>
              </div>
            </div>
      </Modal>
    </div>
  )
}
