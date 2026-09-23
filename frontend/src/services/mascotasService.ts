import api from './api'
import type { Pet, Owner, PaginatedResponse } from '../types'

export interface OwnerCreate {
  full_name: string
  rut: string
  email?: string
  phone: string
  alternative_phone?: string
  address_street: string
  address_number: string
  address_sector: string
  commune?: string
  notes?: string
}

interface PetCreate {
  name: string
  species: string
  breed?: string
  sex: string
  approximate_age?: string
  weight?: number
  color?: string
  microchip_id?: string
  is_sterilized?: boolean
  notes?: string
  owner_id: string
}

export interface RegistroAtomicoPayload {
  propietario: OwnerCreate
  mascota: Omit<PetCreate, 'owner_id'>
}

export interface RegistroAtomicoResponse {
  propietario: Owner
  mascota: Pet
}

export const mascotasService = {
  async listOwners(page = 1, limit = 20, search?: string): Promise<PaginatedResponse<Owner>> {
    const { data } = await api.get('/propietarios', { params: { page, limit, search } })
    return data
  },

  async getOwner(id: string): Promise<Owner> {
    const { data } = await api.get(`/propietarios/${id}`)
    return data
  },

  async createOwnerWithPet(payload: RegistroAtomicoPayload): Promise<RegistroAtomicoResponse> {
    const { data } = await api.post('/propietarios/con-mascota', payload)
    return data
  },

  async createOwner(ownerData: OwnerCreate): Promise<Owner> {
    const { data } = await api.post('/propietarios', ownerData)
    return data
  },

  async updateOwner(id: string, ownerData: Partial<OwnerCreate>): Promise<Owner> {
    const { data } = await api.patch(`/propietarios/${id}`, ownerData)
    return data
  },

  async deleteOwner(id: string): Promise<void> {
    await api.delete(`/propietarios/${id}`)
  },

  async listPets(page = 1, limit = 20, params?: { search?: string; species?: string; owner_id?: string; status?: string }): Promise<PaginatedResponse<Pet>> {
    const { data } = await api.get('/mascotas', { params: { page, limit, ...params } })
    return data
  },

  async getPet(id: string): Promise<Pet> {
    const { data } = await api.get(`/mascotas/${id}`)
    return data
  },

  async createPet(petData: PetCreate): Promise<Pet> {
    const { data } = await api.post('/mascotas', petData)
    return data
  },

  async updatePet(id: string, petData: Partial<PetCreate>): Promise<Pet> {
    const { data } = await api.patch(`/mascotas/${id}`, petData)
    return data
  },

  async deletePet(id: string): Promise<void> {
    await api.delete(`/mascotas/${id}`)
  },

  async getOwnerPets(ownerId: string, page = 1, limit = 20): Promise<PaginatedResponse<Pet>> {
    const { data } = await api.get(`/propietarios/${ownerId}/mascotas`, { params: { page, limit } })
    return data
  },
}
