import { useState, useCallback, type ReactNode } from 'react'

interface ValidationRule {
  required?: boolean
  message: string
}

export function FieldError({ message }: { message?: string }): ReactNode {
  if (!message) return null
  return <p className="mt-1 text-xs text-red-500">{message}</p>
}
