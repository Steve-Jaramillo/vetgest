import api from './api'
import type { Product, StockMovement, PaginatedResponse } from '../types'

interface ProductCreate {
  name: string
  category: string
  batch_number?: string
  quantity?: number
  unit: string
  minimum_stock?: number
  expiration_date?: string
  supplier?: string
  notes?: string
}

export const inventarioService = {
  async list(page = 1, limit = 20, params?: { search?: string; category?: string; low_stock?: boolean; expired?: boolean }): Promise<PaginatedResponse<Product>> {
    const { data } = await api.get('/inventario', { params: { page, limit, ...params } })
    return data
  },

  async get(id: string): Promise<Product> {
    const { data } = await api.get(`/inventario/${id}`)
    return data
  },

  async create(productData: ProductCreate): Promise<Product> {
    const { data } = await api.post('/inventario', productData)
    return data
  },

  async update(id: string, productData: Partial<ProductCreate>): Promise<Product> {
    const { data } = await api.patch(`/inventario/${id}`, productData)
    return data
  },

  async createMovement(productId: string, movementData: { type: string; quantity: number; reason: string }): Promise<StockMovement> {
    const { data } = await api.post(`/inventario/${productId}/movimientos`, movementData)
    return data
  },

  async listMovements(productId: string, page = 1, limit = 20): Promise<PaginatedResponse<StockMovement>> {
    const { data } = await api.get(`/inventario/${productId}/movimientos`, { params: { page, limit } })
    return data
  },

  async getStats(): Promise<{ total: number; low_stock: number; expired: number }> {
    const { data } = await api.get('/inventario/stats/overview')
    return data
  },
}
