import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Stethoscope, Syringe, Scissors, Download } from 'lucide-react'
import { mascotasService } from '../../services/mascotasService'
import { atencionesService } from '../../services/atencionesService'
import { useAuthStore } from '../../stores/authStore'
import { SkeletonCard, SkeletonLine } from '../../components/ui/Skeleton'
import toast from 'react-hot-toast'
import type { Pet, Consultation } from '../../types'

export default function FichaClinicaPage() {
  const { id } = useParams<{ id: string }>()
  const [pet, setPet] = useState<Pet | null>(null)
  const [consultations, setConsultations] = useState<Consultation[]>([])
  const [loading, setLoading] = useState(true)
  const [consultPage, setConsultPage] = useState(1)
  const [totalConsults, setTotalConsults] = useState(0)
  const [downloadingId, setDownloadingId] = useState<string | null>(null)
  const consultLimit = 20
  const user = useAuthStore((s) => s.user)
  const canDownloadPdf = user?.role === 'admin' || user?.role === 'veterinarian'

  const handleDescargarReceta = async (atencionId: string) => {
    setDownloadingId(atencionId)
    try {
      const blob = await atencionesService.downloadRecetaPdf(atencionId)
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `receta_${atencionId.slice(0, 8)}.pdf`
      link.click()
      URL.revokeObjectURL(url)
      toast.success('Receta descargada')
    } catch {
      toast.error('No se pudo generar la receta')
    } finally {
      setDownloadingId(null)
    }
  }

  useEffect(() => {
    if (!id) return
    Promise.all([
      mascotasService.getPet(id),
      atencionesService.list(1, consultLimit, { pet_id: id }),
    ]).then(([petRes, consultRes]) => {
      setPet(petRes)
      setConsultations(consultRes.items)
      setTotalConsults(consultRes.total)
    }).catch(() => toast.error('Error al cargar ficha clínica')).finally(() => setLoading(false))
  }, [id])

  const loadMore = async () => {
    if (!id) return
    const nextPage = consultPage + 1
    try {
      const res = await atencionesService.list(nextPage, consultLimit, { pet_id: id })
      setConsultations((prev) => [...prev, ...res.items])
      setConsultPage(nextPage)
    } catch { toast.error('Error al cargar más atenciones') }
  }

  if (loading) return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div className="flex items-center gap-2 text-sm text-gray-500"><ArrowLeft size={16} /> Volver</div>
      <SkeletonCard rows={5} />
      <div className="card">
        <SkeletonLine className="w-1/4 h-5 mb-4" />
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="p-4 border rounded-lg space-y-2">
              <SkeletonLine className="w-1/3" />
              <SkeletonLine className="w-3/4" />
              <SkeletonLine className="w-1/2" />
            </div>
          ))}
        </div>
      </div>
    </div>
  )
  if (!pet) return <p className="text-gray-500 text-center py-12">Mascota no encontrada</p>

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <Link to="/veterinaria/atenciones" className="inline-flex items-center gap-2 text-sm text-gray-500 hover:text-gray-700">
        <ArrowLeft size={16} /> Volver
      </Link>

      <div className="card">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{pet.name}</h1>
            <p className="text-gray-500 mt-1">
              {pet.species === 'dog' ? 'Perro' : pet.species === 'cat' ? 'Gato' : 'Otro'} · {pet.sex === 'male' ? 'Macho' : 'Hembra'}
              {pet.breed && ` · ${pet.breed}`}
              {pet.approximate_age && ` · ${pet.approximate_age}`}
            </p>
          </div>
          <div className="flex gap-2">
            <Link to={`/veterinaria/nueva-atencion?pet_id=${pet.id}`} className="btn-primary btn-sm">
              <Stethoscope size={16} /> Nueva Atención
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6 pt-6 border-t">
          <div>
            <p className="text-xs text-gray-400">Microchip</p>
            <p className="font-medium text-sm">{pet.microchip_id || '—'}</p>
          </div>
          <div>
            <p className="text-xs text-gray-400">Peso</p>
            <p className="font-medium text-sm">{pet.weight ? `${pet.weight} kg` : '—'}</p>
          </div>
          <div>
            <p className="text-xs text-gray-400">Color</p>
            <p className="font-medium text-sm">{pet.color || '—'}</p>
          </div>
          <div>
            <p className="text-xs text-gray-400">Esterilizado</p>
            <p className="font-medium text-sm">{pet.is_sterilized ? 'Sí' : 'No'}</p>
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="font-semibold text-gray-900 mb-4">Historial de Atenciones ({totalConsults})</h2>
        {consultations.length === 0 ? (
          <p className="text-gray-400 text-sm">Sin atenciones registradas</p>
        ) : (
          <div className="space-y-3">
            {consultations.map((c) => (
              <div key={c.id} className="p-4 border rounded-lg hover:bg-gray-50">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-2">
                    {c.type === 'vaccination' ? <Syringe size={16} className="text-blue-500" />
                      : c.type === 'surgery' ? <Scissors size={16} className="text-red-500" />
                      : <Stethoscope size={16} className="text-purple-500" />}
                    <span className="font-medium text-sm capitalize">{c.type}</span>
                    <span className="text-xs text-gray-400">{new Date(c.date).toLocaleDateString('es-CL')}</span>
                  </div>
                  {canDownloadPdf && (
                    <button
                      onClick={() => handleDescargarReceta(c.id)}
                      disabled={downloadingId === c.id}
                      className="btn-sm btn-secondary"
                    >
                      <Download size={14} />
                      {downloadingId === c.id ? 'Generando…' : 'Descargar Receta'}
                    </button>
                  )}
                </div>
                <p className="text-sm text-gray-600"><strong>Diagnóstico:</strong> {c.diagnosis}</p>
                {c.treatment && <p className="text-sm text-gray-600 mt-1"><strong>Tratamiento:</strong> {c.treatment}</p>}
              </div>
            ))}
            {consultations.length < totalConsults && (
              <button onClick={loadMore} className="btn-secondary w-full mt-2">
                Cargar más atenciones ({consultations.length} de {totalConsults})
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
