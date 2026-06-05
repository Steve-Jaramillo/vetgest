import { useState, useEffect, useCallback } from 'react'

interface UseAsyncState<T> {
  data: T | null
  loading: boolean
  error: string | null
}

export function useAsync<T>(
  fn: () => Promise<T>,
  deps: unknown[],
): UseAsyncState<T> & { refresh: () => void } {
  const [state, setState] = useState<UseAsyncState<T>>({
    data: null,
    loading: true,
    error: null,
  })

  const execute = useCallback(() => {
    let cancelled = false
    setState((s) => ({ ...s, loading: true, error: null }))
    fn()
      .then((data) => {
        if (!cancelled) setState({ data, loading: false, error: null })
      })
      .catch((err: unknown) => {
        if (!cancelled) setState({ data: null, loading: false, error: (err as Error)?.message || 'Error' })
      })
    return () => { cancelled = true }
  }, deps)

  useEffect(() => {
    const cleanup = execute()
    return cleanup
  }, [execute])

  return { ...state, refresh: execute }
}
