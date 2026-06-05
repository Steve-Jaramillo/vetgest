import { describe, it, expect } from 'vitest'
import { renderHook, act } from '@testing-library/react'
import { useForm } from '../hooks/useForm'

describe('useForm', () => {
  it('initializes with default values', () => {
    const { result } = renderHook(() => useForm({ name: '', email: '' }))
    expect(result.current.values).toEqual({ name: '', email: '' })
    expect(result.current.errors).toEqual({})
  })

  it('updates a single field', () => {
    const { result } = renderHook(() => useForm({ name: '', email: '' }))
    act(() => result.current.setValue('name', 'Juan'))
    expect(result.current.values.name).toBe('Juan')
    expect(result.current.values.email).toBe('')
  })

  it('clears error when field is updated', () => {
    const { result } = renderHook(() =>
      useForm({ name: '' }, { name: (v) => (!v ? 'Required' : undefined) })
    )
    act(() => result.current.setValue('name', ''))
    act(() => result.current.validate())
    expect(result.current.errors.name).toBe('Required')

    act(() => result.current.setValue('name', 'Juan'))
    expect(result.current.errors.name).toBeUndefined()
  })

  it('validates all fields', () => {
    const { result } = renderHook(() =>
      useForm(
        { name: '', email: '' },
        {
          name: (v) => (!v ? 'Name required' : undefined),
          email: (v) => (!v ? 'Email required' : undefined),
        }
      )
    )
    act(() => {
      const valid = result.current.validate()
      expect(valid).toBe(false)
    })
    expect(result.current.errors.name).toBe('Name required')
    expect(result.current.errors.email).toBe('Email required')
  })

  it('returns true when validation passes', () => {
    const { result } = renderHook(() =>
      useForm(
        { name: 'Juan', email: 'juan@test.cl' },
        {
          name: (v) => (!v ? 'Required' : undefined),
          email: (v) => (!v ? 'Required' : undefined),
        }
      )
    )
    act(() => {
      const valid = result.current.validate()
      expect(valid).toBe(true)
    })
    expect(result.current.errors).toEqual({})
  })

  it('resets to initial values', () => {
    const { result } = renderHook(() => useForm({ name: '', email: '' }))
    act(() => result.current.setValue('name', 'Juan'))
    act(() => result.current.reset())
    expect(result.current.values).toEqual({ name: '', email: '' })
  })

  it('resets with custom values', () => {
    const { result } = renderHook(() => useForm({ name: '', email: '' }))
    act(() => result.current.reset({ name: 'Custom', email: 'c@t.cl' }))
    expect(result.current.values).toEqual({ name: 'Custom', email: 'c@t.cl' })
  })

  it('clears errors on reset', () => {
    const { result } = renderHook(() => useForm({ name: '' }))
    act(() => result.current.setValue('name', ''))
    act(() => result.current.reset())
    expect(result.current.errors).toEqual({})
  })

  it('validates without rules', () => {
    const { result } = renderHook(() => useForm({ name: '' }))
    act(() => {
      const valid = result.current.validate()
      expect(valid).toBe(true)
    })
  })
})
