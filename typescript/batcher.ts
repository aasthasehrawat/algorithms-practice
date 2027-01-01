export type Loader<K, V> = (keys: K[]) => Promise<Map<K, V>>
export type Scheduler = (flush: () => void) => void

type Waiter<V> = { resolve: (value: V | undefined) => void; reject: (error: unknown) => void }

export function createBatcher<K, V>(load: Loader<K, V>, schedule: Scheduler = queueMicrotask) {
  let queue = new Map<K, Waiter<V>[]>()
  let scheduled = false

  const flush = (): void => {
    scheduled = false
    const batch = queue
    queue = new Map()
    if (batch.size === 0) return
    load([...batch.keys()]).then(
      (found) => {
        for (const [key, waiters] of batch) {
          const value = found.get(key)
          for (const w of waiters) w.resolve(value)
        }
      },
      (error: unknown) => {
        for (const waiters of batch.values()) {
          for (const w of waiters) w.reject(error)
        }
      }
    )
  }

  return function get(key: K): Promise<V | undefined> {
    return new Promise<V | undefined>((resolve, reject) => {
      const waiters = queue.get(key)
      if (waiters) waiters.push({ resolve, reject })
      else queue.set(key, [{ resolve, reject }])
      if (!scheduled) {
        scheduled = true
        schedule(flush)
      }
    })
  }
}
