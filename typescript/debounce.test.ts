import assert from 'node:assert/strict'
import test from 'node:test'

import { debounce } from './debounce.ts'

function recorder(): { calls: number[][]; fn: (n: number) => void } {
  const calls: number[][] = []
  return { calls, fn: (n: number) => calls.push([n]) }
}

test('only the last call in a burst runs', async () => {
  const { calls, fn } = recorder()
  const d = debounce(fn, 20)
  d(1)
  d(2)
  d(3)
  assert.deepEqual(calls, [])
  await new Promise((r) => setTimeout(r, 40))
  assert.deepEqual(calls, [[3]])
  assert.equal(d.pending(), false)
})

test('a gap longer than the wait produces two calls', async () => {
  const { calls, fn } = recorder()
  const d = debounce(fn, 10)
  d(1)
  await new Promise((r) => setTimeout(r, 25))
  d(2)
  await new Promise((r) => setTimeout(r, 25))
  assert.deepEqual(calls, [[1], [2]])
})

test('cancel drops the pending call', async () => {
  const { calls, fn } = recorder()
  const d = debounce(fn, 10)
  d(7)
  d.cancel()
  await new Promise((r) => setTimeout(r, 25))
  assert.deepEqual(calls, [])
  assert.equal(d.pending(), false)
})

test('flush runs the pending call immediately', () => {
  const { calls, fn } = recorder()
  const d = debounce(fn, 1000)
  d(9)
  d.flush()
  assert.deepEqual(calls, [[9]])
  assert.equal(d.pending(), false)
  d.flush()
  assert.deepEqual(calls, [[9]])
})
