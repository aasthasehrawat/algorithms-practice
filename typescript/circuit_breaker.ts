/**
 * A circuit breaker: stop calling something that is already failing.
 *
 * Closed passes calls through and counts consecutive failures. At the
 * threshold it opens and fails fast. After the cooldown it goes half-open and
 * lets exactly one probe through: success closes the breaker, failure opens it
 * again for another cooldown. The clock is injectable so the tests do not wait.
 */

export type BreakerState = 'closed' | 'open' | 'half-open'

export interface BreakerOptions {
  failureThreshold: number
  cooldownMs: number
  now?: () => number
  onStateChange?: (from: BreakerState, to: BreakerState) => void
}

export class CircuitOpenError extends Error {
  constructor() {
    super('circuit is open')
    this.name = 'CircuitOpenError'
  }
}

export class CircuitBreaker {
  private readonly failureThreshold: number
  private readonly cooldownMs: number
  private readonly now: () => number
  private readonly onStateChange?: (from: BreakerState, to: BreakerState) => void
  private current: BreakerState = 'closed'
  private failures = 0
  private openedAt = 0
  private probing = false

  constructor(options: BreakerOptions) {
    if (!Number.isInteger(options.failureThreshold) || options.failureThreshold < 1) {
      throw new RangeError('failureThreshold must be a positive integer')
    }
    if (options.cooldownMs < 0) {
      throw new RangeError('cooldownMs must not be negative')
    }
    this.failureThreshold = options.failureThreshold
    this.cooldownMs = options.cooldownMs
    this.now = options.now ?? Date.now
    this.onStateChange = options.onStateChange
  }

  get state(): BreakerState {
    if (this.current === 'open' && this.now() - this.openedAt >= this.cooldownMs) {
      return 'half-open'
    }
    return this.current
  }

  private move(to: BreakerState): void {
    const from = this.current
    if (from === to) return
    this.current = to
    if (to === 'open') this.openedAt = this.now()
    if (to === 'closed') this.failures = 0
    this.onStateChange?.(from, to)
  }

  async run<T>(work: () => Promise<T> | T): Promise<T> {
    const state = this.state
    if (state === 'open') {
      throw new CircuitOpenError()
    }
    if (state === 'half-open') {
      if (this.probing) throw new CircuitOpenError()
      this.move('half-open')
      this.probing = true
    }

    try {
      const result = await work()
      this.probing = false
      // Reset before moving: a success while already closed keeps the state, and
      // move() returns early when the state does not change.
      this.failures = 0
      this.move('closed')
      return result
    } catch (error) {
      this.probing = false
      if (state === 'half-open') {
        this.move('open')
      } else {
        this.failures++
        if (this.failures >= this.failureThreshold) this.move('open')
      }
      throw error
    }
  }
}
