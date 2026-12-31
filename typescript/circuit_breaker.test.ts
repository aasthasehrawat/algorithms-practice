import assert from 'node:assert/strict'
import test from 'node:test'

import { CircuitBreaker, CircuitOpenError } from './circuit_breaker.ts'

function fakeClock(start = 0): { now: () => number; advance: (ms: number) => void } {
  let current = start
  return {
    now: () => current,
    advance: (ms: number) => {
      current += ms
    }
  }
}

const fail = async (): Promise<never> => {
  throw new Error('upstream down')
}

test('passes calls through while closed', async () => {
  const breaker = new CircuitBreaker({ failureThreshold: 3, cooldownMs: 1000 })
  assert.equal(await breaker.run(async () => 'ok'), 'ok')
  assert.equal(breaker.state, 'closed')
})

test('opens after the failure threshold and then fails fast', async () => {
  const breaker = new CircuitBreaker({ failureThreshold: 2, cooldownMs: 1000 })
  await assert.rejects(breaker.run(fail))
  assert.equal(breaker.state, 'closed')
  await assert.rejects(breaker.run(fail))
  assert.equal(breaker.state, 'open')

  let called = false
  await assert.rejects(
    breaker.run(async () => {
      called = true
      return 'nope'
    }),
    CircuitOpenError
  )
  assert.equal(called, false)
})

test('a success resets the failure count', async () => {
  const breaker = new CircuitBreaker({ failureThreshold: 2, cooldownMs: 1000 })
  await assert.rejects(breaker.run(fail))
  await breaker.run(async () => 'ok')
  await assert.rejects(breaker.run(fail))
  assert.equal(breaker.state, 'closed')
})

test('after the cooldown one probe is allowed and success closes it', async () => {
  const clock = fakeClock()
  const breaker = new CircuitBreaker({ failureThreshold: 1, cooldownMs: 1000, now: clock.now })
  await assert.rejects(breaker.run(fail))
  assert.equal(breaker.state, 'open')

  clock.advance(999)
  await assert.rejects(breaker.run(async () => 'too early'), CircuitOpenError)

  clock.advance(1)
  assert.equal(breaker.state, 'half-open')
  assert.equal(await breaker.run(async () => 'recovered'), 'recovered')
  assert.equal(breaker.state, 'closed')
})

test('a failed probe opens the breaker again for another cooldown', async () => {
  const clock = fakeClock()
  const breaker = new CircuitBreaker({ failureThreshold: 1, cooldownMs: 500, now: clock.now })
  await assert.rejects(breaker.run(fail))
  clock.advance(500)
  await assert.rejects(breaker.run(fail))
  assert.equal(breaker.state, 'open')

  clock.advance(499)
  await assert.rejects(breaker.run(async () => 'still open'), CircuitOpenError)
  clock.advance(1)
  assert.equal(breaker.state, 'half-open')
})

test('half-open allows only one probe at a time', async () => {
  const clock = fakeClock()
  const breaker = new CircuitBreaker({ failureThreshold: 1, cooldownMs: 100, now: clock.now })
  await assert.rejects(breaker.run(fail))
  clock.advance(100)

  let release!: (value: string) => void
  const slow = new Promise<string>((resolve) => {
    release = resolve
  })
  const probe = breaker.run(() => slow)
  await assert.rejects(breaker.run(async () => 'second'), CircuitOpenError)
  release('first')
  assert.equal(await probe, 'first')
  assert.equal(breaker.state, 'closed')
})

test('reports state changes', async () => {
  const seen: string[] = []
  const breaker = new CircuitBreaker({
    failureThreshold: 1,
    cooldownMs: 10,
    now: fakeClock().now,
    onStateChange: (from, to) => seen.push(`${from}->${to}`)
  })
  await assert.rejects(breaker.run(fail))
  assert.deepEqual(seen, ['closed->open'])
})

test('rejects a bad configuration', () => {
  assert.throws(() => new CircuitBreaker({ failureThreshold: 0, cooldownMs: 1 }), RangeError)
  assert.throws(() => new CircuitBreaker({ failureThreshold: 1, cooldownMs: -1 }), RangeError)
})
