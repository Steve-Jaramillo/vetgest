interface CacheEntry<T> {
  data: T
  expiresAt: number
}

const cache = new Map<string, CacheEntry<unknown>>()
const DEFAULT_TTL = 30_000

export const apiCache = {
  get<T>(key: string): T | null {
    const entry = cache.get(key)
    if (!entry) return null
    if (Date.now() > entry.expiresAt) {
      cache.delete(key)
      return null
    }
    return entry.data as T
  },

  set<T>(key: string, data: T, ttl: number = DEFAULT_TTL): void {
    cache.set(key, { data, expiresAt: Date.now() + ttl })
  },

  clear(pattern?: string): void {
    if (!pattern) { cache.clear(); return }
    for (const key of cache.keys()) {
      if (key.includes(pattern)) cache.delete(key)
    }
  },
}
