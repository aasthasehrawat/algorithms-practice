type InFlight<T> = Promise<T>

/** Collapse concurrent calls with the same key into one call, and forget it once it settles. */
export function singleFlight<K, V>(fn: (key: K) => Promise<V>) {
  const inFlight = new Map<K, InFlight<V>>()

  return function call(key: K): Promise<V> {
    const existing = inFlight.get(key)
    if (existing) return existing

    const promise = fn(key).finally(() => {
      inFlight.delete(key)
    })
    inFlight.set(key, promise)
    return promise
  }
}
