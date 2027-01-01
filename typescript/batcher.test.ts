import assert from 'node:assert/strict'
import test from 'node:test'

import { createBatcher } from './batcher.ts'

function manualScheduler(): { schedule: (fn: () => void) => void; run: () => void } {
  const pending: Array<() => void> = []
  return {
    schedule: (fn) => pending.push(fn),
    run: () => {
      const jobs = pending.splice(0)
      for (const job of jobs) job()
    }
  }
}

test('one load call serves every key asked for in the same tick', async () => {
  const clock = manualScheduler()
  const calls: string[][] = []
  const get = createBatcher<string, number>(async (keys) => {
    calls.push(keys)
    return new Map(keys.map((k) => [k, k.length]))
  }, clock.schedule)

  const a = get('aa')
  const b = get('bbb')
  clock.run()
  assert.deepEqual(calls, [['aa', 'bbb']])
  assert.equal(await a, 2)
  assert.equal(await b, 3)
})

test('duplicate keys share one waiter entry and one load', async () => {
  const clock = manualScheduler()
  const calls: string[][] = []
  const get = createBatcher<string, string>(async (keys) => {
    calls.push(keys)
    return new Map(keys.map((k) => [k, k.toUpperCase()]))
  }, clock.schedule)

  const first = get('x')
  const second = get('x')
  clock.run()
  assert.deepEqual(calls, [['x']])
  assert.deepEqual(await Promise.all([first, second]), ['X', 'X'])
})

test('a key the loader does not return resolves undefined', async () => {
  const clock = manualScheduler()
  const get = createBatcher<string, number>(async () => new Map(), clock.schedule)
  const p = get('missing')
  clock.run()
  assert.equal(await p, undefined)
})

test('a failed load rejects everyone in the batch', async () => {
  const clock = manualScheduler()
  const get = createBatcher<string, number>(async () => {
    throw new Error('db down')
  }, clock.schedule)
  const a = get('a')
  const b = get('b')
  clock.run()
  await assert.rejects(a, /db down/)
  await assert.rejects(b, /db down/)
})

test('the next tick starts a new batch', async () => {
  const clock = manualScheduler()
  const calls: string[][] = []
  const get = createBatcher<string, number>(async (keys) => {
    calls.push(keys)
    return new Map(keys.map((k) => [k, 1]))
  }, clock.schedule)

  const first = get('a')
  clock.run()
  await first
  const second = get('b')
  clock.run()
  await second
  assert.deepEqual(calls, [['a'], ['b']])
})
