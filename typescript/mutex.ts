type Waiter = { resolve: (release: () => void) => void; reject: (error: Error) => void; timer?: ReturnType<typeof setTimeout> }

/** A mutex for async work: one holder at a time, waiters queued in order, optional timeout. */
export class Mutex {
  private locked = false
  private readonly waiters: Waiter[] = []

  get lockedNow(): boolean {
    return this.locked
  }

  get queueLength(): number {
    return this.waiters.length
  }

  acquire(timeoutMs?: number): Promise<() => void> {
    if (!this.locked) {
      this.locked = true
      return Promise.resolve(this.makeRelease())
    }
    return new Promise<() => void>((resolve, reject) => {
      const waiter: Waiter = { resolve, reject }
      if (timeoutMs !== undefined) {
        waiter.timer = setTimeout(() => {
          const index = this.waiters.indexOf(waiter)
          if (index !== -1) this.waiters.splice(index, 1)
          reject(new MutexTimeoutError(timeoutMs))
        }, timeoutMs)
      }
      this.waiters.push(waiter)
    })
  }

  async run<T>(task: () => Promise<T>, timeoutMs?: number): Promise<T> {
    const release = await this.acquire(timeoutMs)
    try {
      return await task()
    } finally {
      release()
    }
  }

  private makeRelease(): () => void {
    let released = false
    return () => {
      if (released) return
      released = true
      const next = this.waiters.shift()
      if (next) {
        if (next.timer) clearTimeout(next.timer)
        next.resolve(this.makeRelease())
        return
      }
      this.locked = false
    }
  }
}

export class MutexTimeoutError extends Error {
  constructor(timeoutMs: number) {
    super(`timed out waiting ${timeoutMs}ms for the lock`)
    this.name = 'MutexTimeoutError'
  }
}
