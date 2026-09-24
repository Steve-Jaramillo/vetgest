import api from './api'
import type { Consultation, PaginatedResponse } from '../types'

interface ProductoUsadoPayload {
  producto_id: string
  quantity: number
}

interface ConsultationCreate {
  pet_id: string
  type: string
  anamnesis: string
  diagnosis: string
  treatment?: string
  observations?: string
  is_follow_up?: boolean
  follow_up_date?: string
  cost?: number
  productos?: ProductoUsadoPayload[]
}

export const atencionesService = {
  async list(page = 1, limit = 20, params?: { pet_id?: string; tipo?: string; desde?: string; hasta?: string; search?: string }): Promise<PaginatedResponse<Consultation>> {
    const { data } = await api.get('/atenciones', { params: { page, limit, ...params } })
    return data
  },

  async get(id: string): Promise<Consultation> {
    const { data } = await api.get(`/atenciones/${id}`)
    return data
  },

  async create(consultaData: ConsultationCreate): Promise<Consultation> {
    const { data } = await api.post('/atenciones', consultaData)
    return data
  },

  async update(id: string, consultaData: Partial<ConsultationCreate>): Promise<Consultation> {
    const { data } = await api.patch(`/atenciones/${id}`, consultaData)
    return data
  },

  async getStats(): Promise<{ total: number; this_month: number; by_type: Record<string, number> }> {
    const { data } = await api.get('/atenciones/stats/overview')
    return data
  },

  async downloadRecetaPdf(id: string): Promise<Blob> {
    const { data } = await api.get(`/atenciones/${id}/pdf`, { responseType: 'blob' })
    return data
  },
}
