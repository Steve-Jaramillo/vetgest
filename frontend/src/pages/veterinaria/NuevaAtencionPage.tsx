import { useState, useEffect } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { ArrowLeft, Search, Plus, Check, X } from 'lucide-react'
import { mascotasService } from '../../services/mascotasService'
import { atencionesService } from '../../services/atencionesService'
import { useDebounce } from '../../hooks/useDebounce'
import { apiCache } from '../../services/cacheService'
import { FieldError } from '../../hooks/useFormValidation.tsx'
import type { Pet, Product } from '../../types'
import toast from 'react-hot-toast'

export default function NuevaAtencionPage() {
  const [searchParams] = useSearchParams()
  const preselectedPetId = searchParams.get('pet_id')

  const [step, setStep] = useState<'pet' | 'form'>(preselectedPetId ? 'form' : 'pet')
  const [selectedPet, setSelectedPet] = useState<Pet | null>(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [pets, setPets] = useState<Pet[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [submitting, setSubmitting] = useState(false)
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})
  const [form, setForm] = useState({
    type: 'checkup', anamnesis: '', diagnosis: '', treatment: '',
    observations: '', is_follow_up: false, follow_up_date: '', cost: 0,
    productos: [] as Array<{ producto_id: string; quantity: number; name?: string }>,
  })
  const debouncedSearch = useDebounce(searchTerm, 400)

  useEffect(() => {
    if (preselectedPetId) {
      mascotasService.getPet(preselectedPetId).then(setSelectedPet).catch(() => toast.error('Error al cargar mascota'))
    }
    import('../../services/inventarioService').then(({ inventarioService }) => {
      inventarioService.list(1, 100).then((r) => setProducts(r.items)).catch(() => console.error('Error al cargar inventario'))
    }).catch(() => {})
  }, [preselectedPetId])

  useEffect(() => {
    if (debouncedSearch.trim().length < 2) return
    mascotasService.listPets(1, 20, { search: debouncedSearch }).then((r) => setPets(r.items)).catch(() => console.error('Error al buscar mascotas'))
  }, [debouncedSearch])

  const handleSubmit = async () => {
    const errs: Record<string, string> = {}
    if (!selectedPet) errs.pet = 'Selecciona una mascota'
    if (!form.anamnesis.trim()) errs.anamnesis = 'El motivo de consulta es requerido'
    if (!form.diagnosis.trim()) errs.diagnosis = 'El diagnóstico es requerido'
    setFieldErrors(errs)
    if (Object.keys(errs).length > 0 || !selectedPet) return
    setSubmitting(true)
    try {
      await atencionesService.create({
        pet_id: selectedPet.id,
        type: form.type,
        anamnesis: form.anamnesis,
        diagnosis: form.diagnosis,
        treatment: form.treatment || undefined,
        observations: form.observations || undefined,
        is_follow_up: form.is_follow_up,
        follow_up_date: form.follow_up_date ? new Date(form.follow_up_date).toISOString() : undefined,
        cost: form.cost > 0 ? form.cost : undefined,
        productos: form.productos,
      })
      toast.success('Atención registrada exitosamente')
      apiCache.clear('consultations:')
      setForm({ type: 'checkup', anamnesis: '', diagnosis: '', treatment: '', observations: '', is_follow_up: false, follow_up_date: '', cost: 0, productos: [] })
      setSelectedPet(null)
      setStep('pet')
    } catch (err) {
      console.error('Error al registrar atención:', err)
      toast.error('Error al registrar atención. Revisa la consola para más detalles.')
    }
    setSubmitting(false)
  }

  const toggleProduct = (producto_id: string, name: string) => {
    setForm((f) => {
      const exists = f.productos.find((p) => p.producto_id === producto_id)
      if (exists) {
        return { ...f, productos: f.productos.filter((p) => p.producto_id !== producto_id) }
      }
      return { ...f, productos: [...f.productos, { producto_id, quantity: 1, name }] }
    })
  }

  const updateProductQty = (producto_id: string, delta: number) => {
    setForm((f) => ({
      ...f,
      productos: f.productos.map((p) =>
        p.producto_id === producto_id ? { ...p, quantity: Math.max(1, p.quantity + delta) } : p
      ),
    }))
  }

  const removeProduct = (producto_id: string) => {
    setForm((f) => ({ ...f, productos: f.productos.filter((p) => p.producto_id !== producto_id) }))
  }

  return (
    <div className="max-w-3xl mx-auto space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Nueva Atención</h1>
          <p className="text-gray-500 mt-1">Registra una atención veterinaria en el sistema</p>
        </div>
        <Link to="/veterinaria/atenciones" className="btn-secondary">
          <ArrowLeft size={16} /> Volver
        </Link>
      </div>

      {step === 'pet' && !selectedPet && (
        <div className="card space-y-5">
          <h3 className="font-semibold text-gray-900">1. Seleccionar Mascota</h3>
          <div className="flex gap-3">
            <div className="relative flex-1">
              <Search size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-400" />
              <input className="input pl-10" placeholder="Buscar por nombre, RUT del dueño o microchip..." value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} />
            </div>
          </div>
          {pets.length > 0 && (
            <div className="divide-y divide-gray-100 border rounded-lg">
              {pets.map((p) => (
                <div key={p.id} className="flex items-center justify-between px-4 py-3 hover:bg-gray-50 transition-colors">
                  <div>
                    <p className="font-medium text-sm text-gray-900">{p.name} <span className="text-gray-400 font-normal">({p.species === 'dog' ? 'Perro' : p.species === 'cat' ? 'Gato' : 'Otro'})</span></p>
                    <p className="text-xs text-gray-400 mt-0.5">{p.breed || 'Sin raza'} · {p.microchip_id || 'sin chip'}</p>
                  </div>
                  <button onClick={() => { setSelectedPet(p); setStep('form') }} className="btn btn-primary">
                    <Check size={16} /> Seleccionar
                  </button>
                </div>
              ))}
            </div>
          )}
          {debouncedSearch.trim().length >= 2 && pets.length === 0 && (
            <p className="text-sm text-gray-400 text-center py-4">No se encontraron mascotas con ese criterio</p>
          )}
        </div>
      )}

      {(step === 'form' || selectedPet) && (
        <div className="card space-y-6">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-gray-900">2. Datos de la Atención</h3>
            <button onClick={() => { setSelectedPet(null); setStep('pet') }} className="btn-sm btn-secondary">Cambiar mascota</button>
          </div>
          <div className="bg-blue-50 p-4 rounded-xl border border-blue-200 flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-blue-200 flex items-center justify-center text-blue-700 font-bold text-sm">
              {selectedPet?.name?.charAt(0)?.toUpperCase()}
            </div>
            <div>
              <p className="font-medium text-blue-900">{selectedPet?.name}</p>
              <p className="text-sm text-blue-700">{selectedPet?.species === 'dog' ? 'Perro' : 'Gato'} · {selectedPet?.breed || 'Sin raza'} · {selectedPet?.approximate_age || 'Edad desconocida'}</p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="label">Tipo de Atención</label>
              <select className="input" value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value })}>
                <option value="checkup">Control de Rutina</option>
                <option value="emergency">Emergencia</option>
                <option value="vaccination">Vacunación</option>
                <option value="surgery">Cirugía</option>
                <option value="deworming">Desparasitación</option>
                <option value="other">Otro</option>
              </select>
            </div>
            <div>
              <label className="label">Costo ($)</label>
              <input type="number" min="0" className="input" placeholder="0" value={form.cost || ''} onChange={(e) => setForm({ ...form, cost: parseFloat(e.target.value) || 0 })} />
            </div>
          </div>

          <div>
            <label className="label">Motivo de Consulta <span className="text-red-500">*</span></label>
            <textarea className={`input ${fieldErrors.anamnesis ? 'border-red-400 focus:ring-red-500' : ''}`} rows={3} placeholder="Motivo de consulta, historia del paciente, síntomas..." value={form.anamnesis} onChange={(e) => { setForm({ ...form, anamnesis: e.target.value }); setFieldErrors((prev) => { const n = { ...prev }; delete n.anamnesis; return n }) }} required />
            <FieldError message={fieldErrors.anamnesis} />
          </div>

          <div>
            <label className="label">Diagnóstico <span className="text-red-500">*</span></label>
            <textarea className={`input ${fieldErrors.diagnosis ? 'border-red-400 focus:ring-red-500' : ''}`} rows={3} placeholder="Diagnóstico emitido por el veterinario..." value={form.diagnosis} onChange={(e) => { setForm({ ...form, diagnosis: e.target.value }); setFieldErrors((prev) => { const n = { ...prev }; delete n.diagnosis; return n }) }} required />
            <FieldError message={fieldErrors.diagnosis} />
          </div>

          <div>
            <label className="label">Tratamiento <span className="text-gray-400 font-normal">(opcional)</span></label>
            <textarea className="input" rows={2} placeholder="Tratamiento recetado, dosis, indicaciones..." value={form.treatment} onChange={(e) => setForm({ ...form, treatment: e.target.value })} />
          </div>

          <div>
            <label className="label">Observaciones <span className="text-gray-400 font-normal">(opcional)</span></label>
            <textarea className="input" rows={2} placeholder="Notas adicionales relevantes..." value={form.observations} onChange={(e) => setForm({ ...form, observations: e.target.value })} />
          </div>

          <div className="flex items-center gap-3">
            <input type="checkbox" id="follow-up" checked={form.is_follow_up} onChange={(e) => setForm({ ...form, is_follow_up: e.target.checked })} className="w-4 h-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500" />
            <label htmlFor="follow-up" className="text-sm text-gray-700 cursor-pointer">Esta atención es un control de seguimiento</label>
          </div>
          {form.is_follow_up && (
            <div>
              <label className="label">Fecha de seguimiento</label>
              <input type="date" className="input" value={form.follow_up_date} onChange={(e) => setForm({ ...form, follow_up_date: e.target.value })} />
            </div>
          )}

          <div>
            <label className="label">Productos / Medicamentos Utilizados</label>
            <div className="space-y-2 max-h-48 overflow-y-auto border border-gray-200 rounded-xl p-3">
              {products.length === 0 ? (
                <p className="text-sm text-gray-400 text-center py-4">No hay productos disponibles en inventario</p>
              ) : products.map((p) => (
                <div key={p.id} className="flex items-center justify-between px-3 py-2 hover:bg-gray-50 rounded-lg transition-colors">
                  <div className="flex items-center gap-3">
                    <div className={`w-2 h-2 rounded-full ${p.quantity <= 0 ? 'bg-red-400' : p.quantity <= p.minimum_stock ? 'bg-amber-400' : 'bg-green-400'}`} />
                    <span className="text-sm">{p.name}</span>
                    <span className={`text-xs ${p.quantity <= p.minimum_stock ? 'text-amber-600 font-medium' : 'text-gray-400'}`}>
                      ({p.quantity} {p.unit})
                    </span>
                  </div>
                  <button
                    onClick={() => toggleProduct(p.id, p.name)}
                    className={`btn-sm ${form.productos.some((fp) => fp.producto_id === p.id) ? 'btn-danger' : 'btn-secondary'}`}
                    disabled={p.quantity <= 0 && !form.productos.some((fp) => fp.producto_id === p.id)}
                  >
                    {form.productos.some((fp) => fp.producto_id === p.id) ? <><X size={14} /> Quitar</> : p.quantity <= 0 ? 'Sin stock' : 'Usar'}
                  </button>
                </div>
              ))}
            </div>
            {form.productos.length > 0 && (
              <div className="mt-3 p-3 bg-green-50 border border-green-200 rounded-lg">
                <p className="text-sm text-green-800 font-medium mb-2">Productos seleccionados ({form.productos.length}):</p>
                <div className="space-y-2">
                  {form.productos.map((fp) => (
                    <div key={fp.producto_id} className="flex items-center justify-between bg-white rounded-lg px-3 py-2 border border-green-100">
                      <span className="text-sm text-green-900 font-medium">{fp.name}</span>
                      <div className="flex items-center gap-2">
                        <button onClick={() => updateProductQty(fp.producto_id, -1)} disabled={fp.quantity <= 1} className="btn-sm btn-secondary !px-2 !py-1">−</button>
                        <span className="text-sm font-semibold text-gray-800 w-6 text-center">{fp.quantity}</span>
                        <button onClick={() => updateProductQty(fp.producto_id, 1)} className="btn-sm btn-secondary !px-2 !py-1">+</button>
                        <button onClick={() => removeProduct(fp.producto_id)} className="btn-sm btn-danger !px-2 !py-1"><X size={14} /></button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          <button
            onClick={handleSubmit}
            disabled={submitting}
            className="btn-primary w-full py-3 text-base"
          >
            {submitting ? 'Registrando...' : <><Plus size={20} /> Registrar Atención</>}
          </button>
        </div>
      )}
    </div>
  )
}
