import assert from 'node:assert/strict'
import test from 'node:test'

import { RetryExhaustedError, retry } from './retry.ts'

function recordingSleep(): { delays: number[]; sleep: (ms: number) => Promise<void> } {
  const delays: number[] = []
  return {
    delays,
    sleep: async (ms: number) => {
      delays.push(ms)
    }
  }
}

test('returns the first successful result without sleeping', async () => {
  const { delays, sleep } = recordingSleep()
  const value = await retry(async () => 'ok', { attempts: 3, baseDelayMs: 100, sleep })
  assert.equal(value, 'ok')
  assert.deepEqual(delays, [])
})

test('retries and doubles the delay each time', async () => {
  const { delays, sleep } = recordingSleep()
  let calls = 0
  const value = await retry(
    async (attempt) => {
      calls++
      if (attempt < 4) throw new Error('flaky')
      return attempt
    },
    { attempts: 5, baseDelayMs: 100, sleep }
  )
  assert.equal(value, 4)
  assert.equal(calls, 4)
  assert.deepEqual(delays, [100, 200, 400])
})

test('caps the delay and applies jitter', async () => {
  const { delays, sleep } = recordingSleep()
  await assert.rejects(
    retry(
      async () => {
        throw new Error('always')
      },
      { attempts: 4, baseDelayMs: 100, maxDelayMs: 150, jitter: () => 42, sleep }
    ),
    RetryExhaustedError
  )
  assert.deepEqual(delays, [42, 42, 42])
})

test('stops early when shouldRetry says no', async () => {
  const { delays, sleep } = recordingSleep()
  let calls = 0
  await assert.rejects(
    retry(
      async () => {
        calls++
        throw new Error('fatal')
      },
      { attempts: 5, baseDelayMs: 10, shouldRetry: () => false, sleep }
    ),
    (error: unknown) => {
      assert.ok(error instanceof RetryExhaustedError)
      assert.equal(error.attempts, 1)
      return true
    }
  )
  assert.equal(calls, 1)
  assert.deepEqual(delays, [])
})

test('reports the attempt count when every attempt fails', async () => {
  const { sleep } = recordingSleep()
  await assert.rejects(
    retry(
      async () => {
        throw new Error('nope')
      },
      { attempts: 3, baseDelayMs: 1, sleep }
    ),
    (error: unknown) => {
      assert.ok(error instanceof RetryExhaustedError)
      assert.equal(error.attempts, 3)
      assert.match(error.message, /gave up after 3 attempt/)
      return true
    }
  )
})

test('rejects a bad configuration before calling the operation', async () => {
  let called = false
  await assert.rejects(
    retry(
      async () => {
        called = true
        return 1
      },
      { attempts: 0, baseDelayMs: 10 }
    ),
    RangeError
  )
  assert.equal(called, false)
})
