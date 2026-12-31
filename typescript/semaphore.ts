/**
 * A counting semaphore with a fair queue.
 *
 * `limit` callers may hold a slot at once. Everyone else waits in arrival
 * order, which is what makes the queue predictable when the limit is one and
 * ten requests arrive together. `run` releases the slot whether the work
 * resolves or throws.
 */

export class Semaphore {
  readonly limit: number
  private activeCount = 0
  private readonly queue: Array<() => void> = []

  constructor(limit: number) {
    if (!Number.isInteger(limit) || limit < 1) {
      throw new RangeError('limit must be a positive integer')
    }
    this.limit = limit
  }

  get active(): number {
    return this.activeCount
  }

  get pending(): number {
    return this.queue.length
  }

  acquire(): Promise<() => void> {
    return new Promise((resolve) => {
      const grant = () => {
        this.activeCount++
        let released = false
        resolve(() => {
          if (released) return
          released = true
          this.activeCount--
          const next = this.queue.shift()
          if (next) next()
        })
      }

      if (this.activeCount < this.limit) {
        grant()
      } else {
        this.queue.push(grant)
      }
    })
  }

  async run<T>(work: () => Promise<T> | T): Promise<T> {
    const release = await this.acquire()
    try {
      return await work()
    } finally {
      release()
    }
  }
}
