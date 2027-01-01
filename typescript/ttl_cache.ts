type Entry<V> = { value: V; expiresAt: number }

export class TtlCache<V> {
  private entries = new Map<string, Entry<V>>()
  private readonly ttlMs: number
  private readonly now: () => number
  private readonly maxEntries: number

  constructor(ttlMs: number, now: () => number = Date.now, maxEntries = Infinity) {
    this.ttlMs = ttlMs
    this.now = now
    this.maxEntries = maxEntries
  }

  get size(): number {
    this.sweep()
    return this.entries.size
  }

  get(key: string): V | undefined {
    const entry = this.entries.get(key)
    if (!entry) return undefined
    if (entry.expiresAt <= this.now()) {
      this.entries.delete(key)
      return undefined
    }
    return entry.value
  }

  set(key: string, value: V): void {
    this.entries.delete(key)
    if (this.entries.size >= this.maxEntries) {
      const oldest = this.entries.keys().next()
      if (!oldest.done) this.entries.delete(oldest.value)
    }
    this.entries.set(key, { value, expiresAt: this.now() + this.ttlMs })
  }

  has(key: string): boolean {
    return this.get(key) !== undefined
  }

  sweep(): number {
    const now = this.now()
    let dropped = 0
    for (const [key, entry] of this.entries) {
      if (entry.expiresAt <= now) {
        this.entries.delete(key)
        dropped++
      }
    }
    return dropped
  }
}
