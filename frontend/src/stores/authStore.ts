import { create } from 'zustand'
import type { User } from '../types'
import { authService } from '../services/authService'

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isInitialized: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  initialize: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  isInitialized: false,

  initialize: async () => {
    const token = authService.getToken()
    if (!token) {
      set({ isInitialized: true })
      return
    }
    try {
      const user = await authService.me()
      set({ user, isAuthenticated: true, isInitialized: true })
    } catch {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user')
      set({ user: null, isAuthenticated: false, isInitialized: true })
    }
  },

  login: async (email: string, password: string) => {
    const { user } = await authService.login(email, password)
    set({ user, isAuthenticated: true })
  },

  logout: () => {
    authService.logout()
    set({ user: null, isAuthenticated: false })
  },
}))
