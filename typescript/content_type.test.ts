import assert from 'node:assert/strict'
import test from 'node:test'

import { parseContentType } from './content_type.ts'

test('a bare media type', () => {
  assert.deepEqual(parseContentType('application/json'), {
    type: 'application',
    subtype: 'json',
    parameters: {}
  })
})

test('charset and boundary parameters', () => {
  const parsed = parseContentType('multipart/form-data; boundary=----WebKitFormBoundary')
  assert.equal(parsed?.subtype, 'form-data')
  assert.equal(parsed?.parameters.boundary, '----WebKitFormBoundary')
})

test('quoted values keep their separators and lose their quotes', () => {
  const parsed = parseContentType('text/plain; charset="utf-8"; name="a;b.txt"')
  assert.equal(parsed?.parameters.charset, 'utf-8')
  assert.equal(parsed?.parameters.name, 'a;b.txt')
})

test('type and parameter names are case folded, values are not', () => {
  const parsed = parseContentType('Application/JSON; Charset=UTF-8')
  assert.equal(parsed?.type, 'application')
  assert.equal(parsed?.subtype, 'json')
  assert.equal(parsed?.parameters.charset, 'UTF-8')
})

test('escaped quotes inside a value', () => {
  const parsed = parseContentType('text/plain; name="say \\"hi\\""')
  assert.equal(parsed?.parameters.name, 'say "hi"')
})

test('missing or malformed headers', () => {
  assert.equal(parseContentType(undefined), null)
  assert.equal(parseContentType(''), null)
  assert.equal(parseContentType('   '), null)
  assert.equal(parseContentType('json'), null)
})

test('a parameter without a value is ignored', () => {
  const parsed = parseContentType('text/plain; flag; charset=utf-8')
  assert.deepEqual(parsed?.parameters, { charset: 'utf-8' })
})
