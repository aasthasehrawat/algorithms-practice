import assert from 'node:assert/strict'
import test from 'node:test'

import { stableStringify } from './stable_stringify.ts'

test('key order does not change the output', () => {
  assert.equal(stableStringify({ b: 1, a: 2 }), stableStringify({ a: 2, b: 1 }))
  assert.equal(stableStringify({ b: 1, a: 2 }), '{"a":2,"b":1}')
})

test('nested objects and arrays are sorted too', () => {
  const one = { list: [{ z: 1, y: 2 }], meta: { b: true, a: false } }
  const two = { meta: { a: false, b: true }, list: [{ y: 2, z: 1 }] }
  assert.equal(stableStringify(one), stableStringify(two))
})

test('array order still matters', () => {
  assert.notEqual(stableStringify([1, 2]), stableStringify([2, 1]))
})

test('undefined members are dropped rather than written as null', () => {
  assert.equal(stableStringify({ a: 1, b: undefined }), '{"a":1}')
})

test('dates become ISO strings', () => {
  assert.equal(stableStringify({ at: new Date(0) }), '{"at":"1970-01-01T00:00:00.000Z"}')
})

test('scalars pass through', () => {
  assert.equal(stableStringify(5), '5')
  assert.equal(stableStringify('x'), '"x"')
  assert.equal(stableStringify(null), 'null')
})
