import assert from 'node:assert/strict'
import test from 'node:test'

import { Mutex, MutexTimeoutError } from './mutex.ts'

const tick = (ms = 5): Promise<void> => new Promise((r) => setTimeout(r, ms))

test('only one holder at a time', async () => {
  const mutex = new Mutex()
  let inside = 0
  let peak = 0
  const task = async (): Promise<void> => {
    inside += 1
    peak = Math.max(peak, inside)
    await tick()
    inside -= 1
  }
  await Promise.all([mutex.run(task), mutex.run(task), mutex.run(task)])
  assert.equal(peak, 1)
  assert.equal(mutex.lockedNow, false)
})

test('waiters run in the order they arrived', async () => {
  const mutex = new Mutex()
  const order: string[] = []
  const first = mutex.run(async () => {
    order.push('first')
    await tick(10)
  })
  const second = mutex.run(async () => {
    order.push('second')
  })
  const third = mutex.run(async () => {
    order.push('third')
  })
  await Promise.all([first, second, third])
  assert.deepEqual(order, ['first', 'second', 'third'])
})

test('a throwing task still releases the lock', async () => {
  const mutex = new Mutex()
  await assert.rejects(
    mutex.run(async () => {
      throw new Error('boom')
    }),
    /boom/
  )
  assert.equal(mutex.lockedNow, false)
  assert.equal(await mutex.run(async () => 'after'), 'after')
})

test('a waiter can time out', async () => {
  const mutex = new Mutex()
  const release = await mutex.acquire()
  await assert.rejects(mutex.acquire(10), MutexTimeoutError)
  assert.equal(mutex.queueLength, 0)
  release()
  assert.equal(mutex.lockedNow, false)
})

test('releasing twice does not free a second slot', async () => {
  const mutex = new Mutex()
  const release = await mutex.acquire()
  const waiter = mutex.acquire()
  release()
  release()
  const secondRelease = await waiter
  assert.equal(mutex.lockedNow, true)
  secondRelease()
  assert.equal(mutex.lockedNow, false)
})
