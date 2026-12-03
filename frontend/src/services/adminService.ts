import api from './api'
import type { User, PaginatedResponse } from '../types'

export const adminService = {
  async listUsers(page = 1, limit = 20, search?: string): Promise<PaginatedResponse<User>> {
    const { data } = await api.get('/admin/usuarios', { params: { page, limit, search } })
    return data
  },

  async createUser(userData: { email: string; password: string; full_name: string; role: string }): Promise<User> {
    const { data } = await api.post('/admin/usuarios', userData)
    return data
  },

  async updateUser(id: string, userData: Partial<User & { password?: string }>): Promise<User> {
    const { data } = await api.patch(`/admin/usuarios/${id}`, userData)
    return data
  },

  async deleteUser(id: string): Promise<void> {
    await api.delete(`/admin/usuarios/${id}`)
  },

  async activateUser(id: string): Promise<User> {
    const { data } = await api.patch(`/admin/usuarios/${id}`, { is_active: true })
    return data
  },
}
