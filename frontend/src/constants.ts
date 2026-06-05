export const roleHome: Record<string, string> = {
  admin: '/dashboard',
  veterinarian: '/veterinaria/atenciones',
  assistant: '/recepcion/propietarios',
}

export const ROLES = {
  ALL: ['admin', 'veterinarian', 'assistant'] as const,
  ADMIN_VET: ['admin', 'veterinarian'] as const,
  ADMIN_ASST: ['admin', 'assistant'] as const,
  ADMIN: ['admin'] as const,
} as const
