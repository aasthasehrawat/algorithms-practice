import assert from 'node:assert/strict'
import test from 'node:test'

import { PointerError, resolvePointer } from './json_pointer.ts'

const doc = {
  user: { name: 'aastha', roles: ['admin', 'dev'] },
  'a/b': 1,
  'c~d': 2,
  empty: {}
}

test('the empty pointer is the whole document', () => {
  assert.equal(resolvePointer(doc, ''), doc)
})

test('walks objects and arrays', () => {
  assert.equal(resolvePointer(doc, '/user/name'), 'aastha')
  assert.equal(resolvePointer(doc, '/user/roles/1'), 'dev')
})

test('unescapes the two special tokens', () => {
  assert.equal(resolvePointer(doc, '/a~1b'), 1)
  assert.equal(resolvePointer(doc, '/c~0d'), 2)
})

test('a missing member is an error, not undefined', () => {
  assert.throws(() => resolvePointer(doc, '/user/age'), PointerError)
})

test('array indexes must be plain and in range', () => {
  assert.throws(() => resolvePointer(doc, '/user/roles/2'), PointerError)
  assert.throws(() => resolvePointer(doc, '/user/roles/-'), PointerError)
  assert.throws(() => resolvePointer(doc, '/user/roles/01'), PointerError)
})

test('cannot step into a primitive', () => {
  assert.throws(() => resolvePointer(doc, '/user/name/first'), PointerError)
})

test('a pointer without a leading slash is refused', () => {
  assert.throws(() => resolvePointer(doc, 'user/name'), PointerError)
})
