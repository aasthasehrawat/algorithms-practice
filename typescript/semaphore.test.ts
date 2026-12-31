import assert from 'node:assert/strict'
import test from 'node:test'

import { Semaphore } from './semaphore.ts'

function deferred<T>(): { promise: Promise<T>; resolve: (value: T) => void } {
  let resolve!: (value: T) => void
  const promise = new Promise<T>((r) => {
    resolve = r
  })
  return { promise, resolve }
}

test('never runs more than the limit at once', async () => {
  const semaphore = new Semaphore(2)
  let running = 0
  let peak = 0
  const gates = [deferred<void>(), deferred<void>(), deferred<void>(), deferred<void>()]

  const jobs = gates.map((gate, index) =>
    semaphore.run(async () => {
      running++
      peak = Math.max(peak, running)
      await gate.promise
      running--
      return index
    })
  )

  await new Promise((resolve) => setImmediate(resolve))
  assert.equal(semaphore.active, 2)
  assert.equal(semaphore.pending, 2)

  for (const gate of gates) {
    gate.resolve()
    await new Promise((resolve) => setImmediate(resolve))
  }

  assert.deepEqual(await Promise.all(jobs), [0, 1, 2, 3])
  assert.equal(peak, 2)
  assert.equal(semaphore.active, 0)
})

test('grants slots in arrival order', async () => {
  const semaphore = new Semaphore(1)
  const order: number[] = []
  const gates = [deferred<void>(), deferred<void>(), deferred<void>()]

  const jobs = gates.map((gate, index) =>
    semaphore.run(async () => {
      order.push(index)
      await gate.promise
    })
  )

  for (const gate of gates) {
    gate.resolve()
    await new Promise((resolve) => setImmediate(resolve))
  }
  await Promise.all(jobs)
  assert.deepEqual(order, [0, 1, 2])
})

test('releases the slot when the work throws', async () => {
  const semaphore = new Semaphore(1)
  await assert.rejects(
    semaphore.run(async () => {
      throw new Error('boom')
    }),
    /boom/
  )
  assert.equal(semaphore.active, 0)
  assert.equal(await semaphore.run(async () => 'after'), 'after')
})

test('releasing twice does not free a second slot', async () => {
  const semaphore = new Semaphore(1)
  const release = await semaphore.acquire()
  release()
  release()
  assert.equal(semaphore.active, 0)
  const again = await semaphore.acquire()
  assert.equal(semaphore.active, 1)
  again()
})

test('rejects a bad limit', () => {
  assert.throws(() => new Semaphore(0), RangeError)
  assert.throws(() => new Semaphore(1.5), RangeError)
})
