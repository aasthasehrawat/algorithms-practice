import assert from 'node:assert/strict'
import test from 'node:test'

import { singleFlight } from './single_flight.ts'

test('concurrent calls for one key hit the loader once', async () => {
  let calls = 0
  const load = singleFlight(async (key: string) => {
    calls += 1
    await new Promise((r) => setTimeout(r, 5))
    return key.toUpperCase()
  })

  const results = await Promise.all([load('a'), load('a'), load('a')])
  assert.equal(calls, 1)
  assert.deepEqual(results, ['A', 'A', 'A'])
})

test('different keys are loaded separately', async () => {
  let calls = 0
  const load = singleFlight(async (key: string) => {
    calls += 1
    return key
  })
  await Promise.all([load('a'), load('b')])
  assert.equal(calls, 2)
})

test('a later call loads again after the first settles', async () => {
  let calls = 0
  const load = singleFlight(async () => {
    calls += 1
    return calls
  })
  assert.equal(await load('k'), 1)
  assert.equal(await load('k'), 2)
})

test('a rejection reaches every waiter and is not cached', async () => {
  let calls = 0
  const load = singleFlight(async () => {
    calls += 1
    if (calls === 1) throw new Error('first fails')
    return 'second'
  })

  const a = load('k')
  const b = load('k')
  await assert.rejects(a, /first fails/)
  await assert.rejects(b, /first fails/)
  assert.equal(await load('k'), 'second')
  assert.equal(calls, 2)
})
