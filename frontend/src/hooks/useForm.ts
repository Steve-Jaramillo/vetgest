import { useState, useCallback } from 'react'

type Rule<T> = (value: T, values: Record<string, unknown>) => string | undefined

export function useForm<T extends Record<string, unknown>>(
  initial: T,
  rules?: Partial<Record<keyof T, Rule<T[keyof T]>>>,
) {
  const [values, setValues] = useState<T>(initial)
  const [errors, setErrors] = useState<Partial<Record<keyof T, string>>>({})

  const setValue = useCallback(<K extends keyof T>(key: K, value: T[K]) => {
    setValues((prev) => ({ ...prev, [key]: value }))
    setErrors((prev) => {
      if (prev[key] === undefined) return prev
      const next = { ...prev }
      delete next[key]
      return next
    })
  }, [])

  const validate = useCallback(() => {
    if (!rules) return true
    const newErrors: Partial<Record<keyof T, string>> = {}
    let valid = true
    for (const key of Object.keys(rules) as (keyof T)[]) {
      const rule = rules[key]
      if (rule) {
        const error = rule(values[key], values as Record<string, unknown>)
        if (error) {
          newErrors[key] = error
          valid = false
        }
      }
    }
    setErrors(newErrors)
    return valid
  }, [rules, values])

  const reset = useCallback((newValues?: T) => {
    setValues(newValues ?? initial)
    setErrors({})
  }, [initial])

  return { values, errors, setValue, setValues, validate, reset } as const
}
