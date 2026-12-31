import assert from 'node:assert/strict'
import test from 'node:test'

import { RingBuffer } from './ring_buffer.ts'

test('keeps insertion order while filling', () => {
  const buffer = new RingBuffer<number>(3)
  buffer.push(1)
  buffer.push(2)
  assert.equal(buffer.size, 2)
  assert.equal(buffer.full, false)
  assert.deepEqual(buffer.toArray(), [1, 2])
})

test('overwrites the oldest item when full', () => {
  const buffer = new RingBuffer<number>(3)
  for (const value of [1, 2, 3, 4, 5]) buffer.push(value)
  assert.equal(buffer.size, 3)
  assert.equal(buffer.full, true)
  assert.deepEqual(buffer.toArray(), [3, 4, 5])
})

test('wraps correctly over several laps', () => {
  const buffer = new RingBuffer<string>(2)
  for (const value of ['a', 'b', 'c', 'd', 'e', 'f', 'g']) buffer.push(value)
  assert.deepEqual(buffer.toArray(), ['f', 'g'])
})

test('capacity of one holds only the latest value', () => {
  const buffer = new RingBuffer<number>(1)
  buffer.push(1)
  buffer.push(2)
  assert.deepEqual(buffer.toArray(), [2])
})

test('last returns at most what is stored, newest last', () => {
  const buffer = new RingBuffer<number>(3)
  buffer.push(1)
  buffer.push(2)
  assert.deepEqual(buffer.last(5), [1, 2])
  buffer.push(3)
  buffer.push(4)
  assert.deepEqual(buffer.last(2), [3, 4])
  assert.deepEqual(buffer.last(0), [])
})

test('rejects a bad capacity', () => {
  assert.throws(() => new RingBuffer(0), RangeError)
  assert.throws(() => new RingBuffer(2.5), RangeError)
})
