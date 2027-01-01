import assert from 'node:assert/strict'
import test from 'node:test'

import { AsyncQueue } from './async_queue.ts'

const tick = (): Promise<void> => new Promise((r) => setTimeout(r, 5))

test('never runs more than the limit at once', async () => {
  const queue = new AsyncQueue(2)
  let running = 0
  let peak = 0
  const task = async (): Promise<number> => {
    running += 1
    peak = Math.max(peak, running)
    await tick()
    running -= 1
    return running
  }
  await Promise.all([queue.run(task), queue.run(task), queue.run(task), queue.run(task)])
  assert.equal(peak, 2)
  assert.equal(queue.size, 0)
})

test('returns each task result to its own caller', async () => {
  const queue = new AsyncQueue(1)
  const results = await Promise.all([
    queue.run(async () => 'a'),
    queue.run(async () => 'b'),
    queue.run(async () => 'c')
  ])
  assert.deepEqual(results, ['a', 'b', 'c'])
})

test('a failed task frees its slot and rejects only its caller', async () => {
  const queue = new AsyncQueue(1)
  const bad = queue.run(async () => {
    throw new Error('boom')
  })
  const good = queue.run(async () => 'ok')
  await assert.rejects(bad, /boom/)
  assert.equal(await good, 'ok')
})

test('onIdle resolves once the queue drains', async () => {
  const queue = new AsyncQueue(2)
  let done = false
  const work = Promise.all([queue.run(tick), queue.run(tick)]).then(() => {
    done = true
  })
  await queue.onIdle()
  assert.equal(queue.size, 0)
  await work
  assert.equal(done, true)
})

test('onIdle resolves immediately on an empty queue', async () => {
  await new AsyncQueue(1).onIdle()
})

test('a limit below one is refused', () => {
  assert.throws(() => new AsyncQueue(0), RangeError)
})
