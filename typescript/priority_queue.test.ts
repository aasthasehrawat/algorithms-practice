import assert from 'node:assert/strict'
import test from 'node:test'

import { PriorityQueue } from './priority_queue.ts'

test('pops in priority order', () => {
  const pq = new PriorityQueue<string>()
  pq.push('low', 9)
  pq.push('high', 1)
  pq.push('mid', 5)
  assert.equal(pq.size, 3)
  assert.deepEqual([pq.pop(), pq.pop(), pq.pop()], ['high', 'mid', 'low'])
  assert.equal(pq.pop(), undefined)
})

test('peek does not remove', () => {
  const pq = new PriorityQueue<number>()
  pq.push(1, 2)
  assert.equal(pq.peek(), 1)
  assert.equal(pq.size, 1)
})

test('keeps order when priorities arrive sorted backwards', () => {
  const pq = new PriorityQueue<number>()
  for (let i = 20; i > 0; i--) pq.push(i, i)
  const out: number[] = []
  while (pq.size > 0) out.push(pq.pop() as number)
  assert.deepEqual(out, Array.from({ length: 20 }, (_, i) => i + 1))
})

test('ties keep a usable item', () => {
  const pq = new PriorityQueue<string>()
  pq.push('a', 1)
  pq.push('b', 1)
  assert.ok(['a', 'b'].includes(pq.pop() as string))
})
