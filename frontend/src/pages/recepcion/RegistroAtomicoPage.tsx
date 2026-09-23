import { useState, useEffect } from 'react'
import { Search, Plus, Check } from 'lucide-react'
import { AxiosError } from 'axios'
import { mascotasService, type OwnerCreate } from '../../services/mascotasService'
import { useDebounce } from '../../hooks/useDebounce'
import { apiCache } from '../../services/cacheService'
import { FieldError } from '../../hooks/useFormValidation.tsx'
import type { Owner } from '../../types'
import toast from 'react-hot-toast'

export default function RegistroAtomicoPage() {
  const [step, setStep] = useState<'owner' | 'pet'>('owner')
  const [searchRut, setSearchRut] = useState('')
  const [searchResult, setSearchResult] = useState<Owner | null>(null)
  const [loading, setLoading] = useState(false)
  const debouncedRut = useDebounce(searchRut, 500)

  useEffect(() => {
    if (!debouncedRut.trim() || debouncedRut.trim().length < 7) {
      setSearchResult(null)
      return
    }
    mascotasService.listOwners(1, 5, debouncedRut).then((res) => {
      setSearchResult(res.items[0] || null)
    }).catch(() => console.error('Error al buscar propietario'))
  }, [debouncedRut])

  const [ownerForm, setOwnerForm] = useState({
    full_name: '', rut: '', phone: '', email: '',
    address_street: '', address_number: '', address_sector: '',
  })
  const [ownerErrors, setOwnerErrors] = useState<Record<string, string>>({})
  const [selectedOwner, setSelectedOwner] = useState<Owner | null>(null)
  // Propietario NUEVO aún no persistido: se crea junto a la mascota en una sola llamada atómica
  const [ownerDraft, setOwnerDraft] = useState<OwnerCreate | null>(null)
  const [petForm, setPetForm] = useState({
    name: '', species: 'dog', breed: '', sex: 'male',
    approximate_age: '', weight: 0, color: '', microchip_id: '',
    notes: '',
  })

  const searchOwner = async () => {
    if (!searchRut.trim()) return
    setLoading(true)
    try {
      const res = await mascotasService.listOwners(1, 5, searchRut)
      if (res.items.length > 0) {
        setSearchResult(res.items[0])
      } else {
        setSearchResult(null)
        toast('Propietario no encontrado. Completa el formulario.', { icon: 'ℹ️' })
      }
    } catch { toast.error('Error al buscar'); console.error('Error al buscar propietario por RUT') }
    setLoading(false)
  }

  const handleSelectOwner = (owner: Owner) => {
    setSelectedOwner(owner)
    setOwnerDraft(null)
    setStep('pet')
  }

  const formatRut = (raw: string): string => {
    const clean = raw.replace(/\./g, '').replace(/-/g, '').trim().toUpperCase()
    if (clean.length < 2) return clean
    const body = clean.slice(0, -1)
    const dv = clean.slice(-1)
    return `${body}-${dv}`
  }

  const handleCreateOwner = async () => {
    const errs: Record<string, string> = {}
    if (!ownerForm.full_name.trim()) errs.full_name = 'Nombre requerido'
    if (!ownerForm.rut.trim()) errs.rut = 'RUT requerido'
    if (!ownerForm.phone.trim()) errs.phone = 'Teléfono requerido'
    if (!ownerForm.address_street.trim()) errs.address_street = 'Calle requerida'
    if (!ownerForm.address_number.trim()) errs.address_number = 'Número requerido'
    if (!ownerForm.address_sector.trim()) errs.address_sector = 'Sector requerido'
    setOwnerErrors(errs)
    if (Object.keys(errs).length > 0) return
    // No se persiste todavía: el propietario nuevo se crea junto a la mascota
    // en la llamada atómica POST /propietarios/con-mascota al final del paso 2
    setOwnerDraft({
      ...ownerForm,
      rut: formatRut(ownerForm.rut),
      email: ownerForm.email || undefined,
    })
    setSelectedOwner(null)
    setStep('pet')
  }

  const handleRegisterPet = async () => {
    if (!selectedOwner && !ownerDraft) return
    if (!petForm.name.trim()) { toast.error('El nombre de la mascota es requerido'); return }
    try {
      if (selectedOwner) {
        // Propietario existente: solo se registra la mascota
        await mascotasService.createPet({ ...petForm, weight: petForm.weight || undefined, owner_id: selectedOwner.id })
      } else if (ownerDraft) {
        // Propietario nuevo: registro atómico de propietario + mascota en una sola llamada
        await mascotasService.createOwnerWithPet({
          propietario: ownerDraft,
          mascota: { ...petForm, weight: petForm.weight || undefined },
        })
      }
      apiCache.clear('owners:')
      toast.success(`Mascota ${petForm.name} registrada exitosamente`)
      setPetForm({ name: '', species: 'dog', breed: '', sex: 'male', approximate_age: '', weight: 0, color: '', microchip_id: '', notes: '' })
      setStep('owner')
      setSelectedOwner(null)
      setOwnerDraft(null)
      setSearchRut('')
      setSearchResult(null)
    } catch (err) {
      const detail = (err as AxiosError<{ detail?: unknown }>).response?.data?.detail
      // detail puede ser string (errores de negocio) o array de errores de validación (422)
      const message = typeof detail === 'string'
        ? detail
        : Array.isArray(detail)
          ? (detail[0] as { msg?: string } | undefined)?.msg
          : undefined
      toast.error(message || 'Error al registrar. La operación fue revertida y ningún dato persistió')
      console.error(err)
    }
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Registro Rápido</h1>
        <p className="text-gray-500 mt-1">Registra un propietario y su mascota en un solo flujo</p>
      </div>

      <div className="flex items-center gap-2 text-sm">
        <div className={`flex items-center gap-2 ${step === 'owner' ? 'text-primary-600 font-semibold' : 'text-green-600'}`}>
          {step === 'pet' ? <Check size={16} /> : <span className="w-6 h-6 rounded-full bg-primary-600 text-white flex items-center justify-center text-xs font-bold">1</span>}
          Propietario
        </div>
        <div className="flex-1 h-px bg-gray-300" />
        <div className={`flex items-center gap-2 ${step === 'pet' ? 'text-primary-600 font-semibold' : 'text-gray-400'}`}>
          <span className="w-6 h-6 rounded-full bg-gray-300 text-white flex items-center justify-center text-xs font-bold">2</span>
          Mascota
        </div>
      </div>

      {step === 'owner' && (
        <div className="card space-y-6">
          <div className="flex gap-2">
            <input
              className="input flex-1"
              placeholder="Buscar por RUT (12.345.678-9)"
              value={searchRut}
              onChange={(e) => setSearchRut(e.target.value)}
            />
            <button onClick={searchOwner} disabled={loading} className="btn-secondary" type="button">
              <Search size={18} />
            </button>
          </div>

          {searchResult && (
            <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg border border-green-200">
              <div>
                <p className="font-medium text-green-800">{searchResult.full_name}</p>
                <p className="text-sm text-green-600">{searchResult.rut} — {searchResult.phone}</p>
              </div>
              <button onClick={() => handleSelectOwner(searchResult)} className="btn-sm btn-primary">Seleccionar</button>
            </div>
          )}

          <div className="border-t pt-4">
            <h3 className="font-medium text-gray-700 mb-4">
              {searchResult ? 'o registra un nuevo propietario' : 'Registrar Nuevo Propietario'}
            </h3>
            <div className="grid grid-cols-2 gap-4">
              <div className="col-span-2">
                <label className="label">Nombre Completo <span className="text-red-500">*</span></label>
                <input className={`input ${ownerErrors.full_name ? 'border-red-400' : ''}`} value={ownerForm.full_name} onChange={(e) => { setOwnerForm({ ...ownerForm, full_name: e.target.value }); setOwnerErrors((p) => { const n = { ...p }; delete n.full_name; return n }) }} required />
                <FieldError message={ownerErrors.full_name} />
              </div>
              <div>
                <label className="label">RUT <span className="text-red-500">*</span></label>
                <input className={`input ${ownerErrors.rut ? 'border-red-400' : ''}`} placeholder="12.345.678-9" value={ownerForm.rut} onChange={(e) => { setOwnerForm({ ...ownerForm, rut: e.target.value }); setOwnerErrors((p) => { const n = { ...p }; delete n.rut; return n }) }} required />
                <FieldError message={ownerErrors.rut} />
              </div>
              <div>
                <label className="label">Teléfono <span className="text-red-500">*</span></label>
                <input className={`input ${ownerErrors.phone ? 'border-red-400' : ''}`} placeholder="+56912345678" value={ownerForm.phone} onChange={(e) => { setOwnerForm({ ...ownerForm, phone: e.target.value }); setOwnerErrors((p) => { const n = { ...p }; delete n.phone; return n }) }} required />
                <FieldError message={ownerErrors.phone} />
              </div>
              <div className="col-span-2">
                <label className="label">Email <span className="text-gray-400 font-normal">(opcional)</span></label>
                <input type="email" className="input" value={ownerForm.email} onChange={(e) => setOwnerForm({ ...ownerForm, email: e.target.value })} />
              </div>
              <div className="col-span-2">
                <label className="label">Dirección</label>
                <div className="grid grid-cols-3 gap-2">
                  <div>
                    <input className={`input ${ownerErrors.address_street ? 'border-red-400' : ''}`} placeholder="Calle" value={ownerForm.address_street} onChange={(e) => { setOwnerForm({ ...ownerForm, address_street: e.target.value }); setOwnerErrors((p) => { const n = { ...p }; delete n.address_street; return n }) }} required />
                    <FieldError message={ownerErrors.address_street} />
                  </div>
                  <div>
                    <input className={`input ${ownerErrors.address_number ? 'border-red-400' : ''}`} placeholder="Número" value={ownerForm.address_number} onChange={(e) => { setOwnerForm({ ...ownerForm, address_number: e.target.value }); setOwnerErrors((p) => { const n = { ...p }; delete n.address_number; return n }) }} required />
                    <FieldError message={ownerErrors.address_number} />
                  </div>
                  <div>
                    <input className={`input ${ownerErrors.address_sector ? 'border-red-400' : ''}`} placeholder="Sector" value={ownerForm.address_sector} onChange={(e) => { setOwnerForm({ ...ownerForm, address_sector: e.target.value }); setOwnerErrors((p) => { const n = { ...p }; delete n.address_sector; return n }) }} required />
                    <FieldError message={ownerErrors.address_sector} />
                  </div>
                </div>
              </div>
            </div>
            <button onClick={handleCreateOwner} className="btn-primary mt-4 w-full">
              <Plus size={18} />
              Registrar Propietario y Continuar
            </button>
          </div>
        </div>
      )}

      {step === 'pet' && (selectedOwner || ownerDraft) && (
        <div className="card space-y-4">
          <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
            <p className="text-sm text-blue-800"><strong>Propietario:</strong> {selectedOwner?.full_name ?? ownerDraft?.full_name} — {selectedOwner?.rut ?? ownerDraft?.rut}{ownerDraft && ' (se registrará junto a la mascota)'}</p>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="col-span-2">
              <label className="label">Nombre de la Mascota</label>
              <input className="input" value={petForm.name} onChange={(e) => setPetForm({ ...petForm, name: e.target.value })} required />
            </div>
            <div>
              <label className="label">Especie</label>
              <select className="input" value={petForm.species} onChange={(e) => setPetForm({ ...petForm, species: e.target.value })}>
                <option value="dog">Perro</option>
                <option value="cat">Gato</option>
                <option value="other">Otro</option>
              </select>
            </div>
            <div>
              <label className="label">Sexo</label>
              <select className="input" value={petForm.sex} onChange={(e) => setPetForm({ ...petForm, sex: e.target.value })}>
                <option value="male">Macho</option>
                <option value="female">Hembra</option>
              </select>
            </div>
            <div>
              <label className="label">Raza</label>
              <input className="input" value={petForm.breed} onChange={(e) => setPetForm({ ...petForm, breed: e.target.value })} />
            </div>
            <div>
              <label className="label">Color</label>
              <input className="input" value={petForm.color} onChange={(e) => setPetForm({ ...petForm, color: e.target.value })} />
            </div>
            <div>
              <label className="label">Edad Aproximada</label>
              <input className="input" placeholder="3 años" value={petForm.approximate_age} onChange={(e) => setPetForm({ ...petForm, approximate_age: e.target.value })} />
            </div>
            <div>
              <label className="label">Peso (kg)</label>
              <input type="number" step="0.1" className="input" value={petForm.weight || ''} onChange={(e) => setPetForm({ ...petForm, weight: parseFloat(e.target.value) || 0 })} />
            </div>
            <div className="col-span-2">
              <label className="label">Microchip (opcional)</label>
              <input className="input" value={petForm.microchip_id} onChange={(e) => setPetForm({ ...petForm, microchip_id: e.target.value })} />
            </div>
            <div className="col-span-2">
              <label className="label">Notas</label>
              <textarea className="input" rows={2} value={petForm.notes} onChange={(e) => setPetForm({ ...petForm, notes: e.target.value })} />
            </div>
          </div>

          <button onClick={handleRegisterPet} className="btn-primary w-full">
            <Plus size={18} />
            Registrar Mascota
          </button>
        </div>
      )}
    </div>
  )
}
