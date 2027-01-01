export class AsyncQueue {
  private readonly limit: number
  private active = 0
  private readonly waiting: Array<() => void> = []
  private readonly idle: Array<() => void> = []

  constructor(limit: number) {
    if (limit < 1) throw new RangeError('limit must be at least 1')
    this.limit = limit
  }

  get size(): number {
    return this.active
  }

  async run<T>(task: () => Promise<T>): Promise<T> {
    if (this.active >= this.limit) {
      await new Promise<void>((resolve) => this.waiting.push(resolve))
    }
    this.active += 1
    try {
      return await task()
    } finally {
      this.active -= 1
      const next = this.waiting.shift()
      if (next) next()
      if (this.active === 0) {
        for (const resolve of this.idle.splice(0)) resolve()
      }
    }
  }

  onIdle(): Promise<void> {
    if (this.active === 0) return Promise.resolve()
    return new Promise<void>((resolve) => this.idle.push(resolve))
  }
}
