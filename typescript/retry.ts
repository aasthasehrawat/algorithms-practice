/**
 * Retry a failing async call with exponential backoff.
 *
 * The delay doubles from `baseDelayMs`, is capped at `maxDelayMs`, and passes
 * through `jitter` so that a fleet of clients that failed together does not
 * come back together. Sleeping is injectable, which keeps the tests instant and
 * lets the caller plug in an abortable sleep.
 */

export interface RetryOptions {
  attempts: number
  baseDelayMs: number
  maxDelayMs?: number
  jitter?: (delayMs: number) => number
  shouldRetry?: (error: unknown, attempt: number) => boolean
  sleep?: (delayMs: number) => Promise<void>
}

export class RetryExhaustedError extends Error {
  readonly attempts: number
  readonly cause: unknown

  constructor(attempts: number, cause: unknown) {
    super(`gave up after ${attempts} attempt(s): ${describe(cause)}`)
    this.name = 'RetryExhaustedError'
    this.attempts = attempts
    this.cause = cause
  }
}

function describe(error: unknown): string {
  if (error instanceof Error) return error.message
  return String(error)
}

export const realSleep = (delayMs: number): Promise<void> =>
  new Promise((resolve) => setTimeout(resolve, delayMs))

export async function retry<T>(
  operation: (attempt: number) => Promise<T>,
  options: RetryOptions
): Promise<T> {
  const { attempts, baseDelayMs } = options
  if (!Number.isInteger(attempts) || attempts < 1) {
    throw new RangeError('attempts must be a positive integer')
  }
  if (baseDelayMs < 0) {
    throw new RangeError('baseDelayMs must not be negative')
  }

  const maxDelayMs = options.maxDelayMs ?? Number.POSITIVE_INFINITY
  const sleep = options.sleep ?? realSleep
  const jitter = options.jitter ?? ((delay: number) => delay)
  const shouldRetry = options.shouldRetry ?? (() => true)

  let lastError: unknown
  for (let attempt = 1; attempt <= attempts; attempt++) {
    try {
      return await operation(attempt)
    } catch (error) {
      lastError = error
      const isLast = attempt === attempts
      if (isLast || !shouldRetry(error, attempt)) {
        throw new RetryExhaustedError(attempt, error)
      }
      const backoff = Math.min(baseDelayMs * 2 ** (attempt - 1), maxDelayMs)
      await sleep(jitter(backoff))
    }
  }
  throw new RetryExhaustedError(attempts, lastError)
}
