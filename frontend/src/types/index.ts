export interface User {
  id: string
  email: string
  full_name: string
  role: 'admin' | 'veterinarian' | 'assistant'
  is_active: boolean
  last_login: string | null
  created_at: string
}

export interface Owner {
  id: string
  full_name: string
  rut: string
  email: string | null
  phone: string
  alternative_phone: string | null
  address_street: string
  address_number: string
  address_sector: string
  commune: string
  region: string
  latitude: number | null
  longitude: number | null
  notes: string | null
  created_at: string
  updated_at: string
  mascotas_count?: number
}

export interface Pet {
  id: string
  name: string
  species: 'dog' | 'cat' | 'other'
  breed: string | null
  sex: 'male' | 'female'
  birth_date: string | null
  approximate_age: string | null
  weight: number | null
  color: string | null
  fur_type: string | null
  microchip_id: string | null
  is_sterilized: boolean
  sterilization_date: string | null
  photo_url: string | null
  status: 'active' | 'deceased' | 'transferred'
  rcm_id: string | null
  notes: string | null
  owner_id: string
  owner_name?: string
  created_at: string
  updated_at: string
}

export interface Consultation {
  id: string
  pet_id: string
  pet_name?: string
  veterinarian_id: string
  veterinarian_name?: string
  date: string
  type: 'checkup' | 'emergency' | 'vaccination' | 'surgery' | 'deworming' | 'other'
  anamnesis: string
  diagnosis: string
  treatment: string | null
  observations: string | null
  is_follow_up: boolean
  follow_up_date: string | null
  cost: number | null
  created_at: string
  productos_usados?: Array<{ producto_id: string; quantity: number; name?: string }>
}

export interface Product {
  id: string
  name: string
  category: string
  batch_number: string | null
  quantity: number
  unit: string
  minimum_stock: number
  expiration_date: string | null
  supplier: string | null
  notes: string | null
  created_at: string
  updated_at: string
  is_low_stock?: boolean
  is_expired?: boolean
}

export interface StockMovement {
  id: string
  producto_id: string
  type: 'in' | 'out' | 'expired' | 'adjustment'
  quantity: number
  reason: string
  created_at: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  limit: number
}

export interface DashboardData {
  pets: { total: number; this_month: number }
  owners: { total: number }
  consultations: { total: number; this_month: number }
  species_distribution: Record<string, number>
  low_stock_items: number
}
