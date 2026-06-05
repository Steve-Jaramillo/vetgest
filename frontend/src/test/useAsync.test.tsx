import { describe, it, expect, vi } from 'vitest'
import { renderHook, waitFor } from '@testing-library/react'
import { useAsync } from '../hooks/useAsync'

describe('useAsync', () => {
  it('returns loading initially', () => {
    const fn = vi.fn().mockResolvedValue('data')
    const { result } = renderHook(() => useAsync(fn, []))
    expect(result.current.loading).toBe(true)
    expect(result.current.data).toBeNull()
    expect(result.current.error).toBeNull()
  })

  it('returns data on success', async () => {
    const fn = vi.fn().mockResolvedValue('hello')
    const { result } = renderHook(() => useAsync(fn, []))
    await waitFor(() => expect(result.current.loading).toBe(false))
    expect(result.current.data).toBe('hello')
    expect(result.current.error).toBeNull()
  })

  it('returns error on failure', async () => {
    const fn = vi.fn().mockRejectedValue(new Error('fail'))
    const { result } = renderHook(() => useAsync(fn, []))
    await waitFor(() => expect(result.current.loading).toBe(false))
    expect(result.current.data).toBeNull()
    expect(result.current.error).toBe('fail')
  })

  it('cancels stale requests', async () => {
    const fn1 = vi.fn().mockImplementation(() => new Promise((r) => setTimeout(() => r('first'), 100)))
    const fn2 = vi.fn().mockResolvedValue('second')

    const { result, rerender } = renderHook(({ fn }) => useAsync(fn, [fn]), {
      initialProps: { fn: fn1 },
    })

    rerender({ fn: fn2 })

    await waitFor(() => expect(result.current.loading).toBe(false))
    expect(result.current.data).toBe('second')
  })

  it('exposes refresh function', async () => {
    let callCount = 0
    const fn = vi.fn().mockImplementation(() => {
      callCount++
      return Promise.resolve(`call-${callCount}`)
    })
    const { result } = renderHook(() => useAsync(fn, []))
    await waitFor(() => expect(result.current.data).toBe('call-1'))

    result.current.refresh()
    await waitFor(() => expect(result.current.data).toBe('call-2'))
    expect(callCount).toBe(2)
  })
})
