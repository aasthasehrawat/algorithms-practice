import assert from 'node:assert/strict'
import test from 'node:test'

import { deepEqual } from './deep_equal.ts'

test('flat objects compare by value', () => {
  assert.equal(deepEqual({ a: 1, b: 'x' }, { b: 'x', a: 1 }), true)
})

test('extra key fails', () => {
  assert.equal(deepEqual({ a: 1 }, { a: 1, b: undefined }), false)
})

test('nested arrays and objects', () => {
  const left = { list: [1, { deep: [true, null] }] }
  const right = { list: [1, { deep: [true, null] }] }
  assert.equal(deepEqual(left, right), true)
  assert.equal(deepEqual(left, { list: [1, { deep: [true] }] }), false)
})

test('dates compare by timestamp', () => {
  assert.equal(deepEqual(new Date(1000), new Date(1000)), true)
  assert.equal(deepEqual(new Date(1000), new Date(1001)), false)
  assert.equal(deepEqual(new Date(1000), 1000), false)
})

test('NaN equals NaN and null is not an object', () => {
  assert.equal(deepEqual(NaN, NaN), true)
  assert.equal(deepEqual(null, {}), false)
  assert.equal(deepEqual([], {}), false)
})
