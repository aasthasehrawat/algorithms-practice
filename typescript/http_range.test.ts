import assert from 'node:assert/strict'
import test from 'node:test'

import { parseRange, RangeNotSatisfiableError } from './http_range.ts'

test('a simple range', () => {
  assert.deepEqual(parseRange('bytes=0-99', 1000), [{ start: 0, end: 99 }])
})

test('an open ended range runs to the last byte', () => {
  assert.deepEqual(parseRange('bytes=500-', 1000), [{ start: 500, end: 999 }])
})

test('a suffix range counts back from the end', () => {
  assert.deepEqual(parseRange('bytes=-200', 1000), [{ start: 800, end: 999 }])
  assert.deepEqual(parseRange('bytes=-5000', 1000), [{ start: 0, end: 999 }])
})

test('multiple ranges', () => {
  assert.deepEqual(parseRange('bytes=0-9, 20-29', 100), [
    { start: 0, end: 9 },
    { start: 20, end: 29 }
  ])
})

test('an end past the size is clamped', () => {
  assert.deepEqual(parseRange('bytes=990-2000', 1000), [{ start: 990, end: 999 }])
})

test('a start past the size is unsatisfiable', () => {
  assert.throws(() => parseRange('bytes=1000-1005', 1000), RangeNotSatisfiableError)
})

test('missing or unreadable headers mean the whole body', () => {
  assert.equal(parseRange(undefined, 100), null)
  assert.equal(parseRange('items=0-1', 100), null)
  assert.equal(parseRange('bytes=abc-def', 100), null)
  assert.equal(parseRange('bytes=5-1', 100), null)
  assert.equal(parseRange('bytes=-0', 100), null)
})
