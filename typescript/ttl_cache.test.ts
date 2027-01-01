import assert from 'node:assert/strict'
import test from 'node:test'

import { TtlCache } from './ttl_cache.ts'

function clock(start = 0): { now: () => number; advance: (ms: number) => void } {
  let t = start
  return { now: () => t, advance: (ms: number) => { t += ms } }
}

test('serves a value until the ttl runs out', () => {
  const c = clock()
  const cache = new TtlCache<string>(100, c.now)
  cache.set('a', 'x')
  assert.equal(cache.get('a'), 'x')
  c.advance(99)
  assert.equal(cache.get('a'), 'x')
  c.advance(2)
  assert.equal(cache.get('a'), undefined)
})

test('expired entries do not count toward size', () => {
  const c = clock()
  const cache = new TtlCache<number>(50, c.now)
  cache.set('a', 1)
  cache.set('b', 2)
  assert.equal(cache.size, 2)
  c.advance(60)
  assert.equal(cache.size, 0)
})

test('sweep reports how many it dropped', () => {
  const c = clock()
  const cache = new TtlCache<number>(10, c.now)
  cache.set('a', 1)
  c.advance(5)
  cache.set('b', 2)
  c.advance(6)
  assert.equal(cache.sweep(), 1)
  assert.equal(cache.get('b'), 2)
})

test('evicts the oldest key at the size limit', () => {
  const c = clock()
  const cache = new TtlCache<number>(1000, c.now, 2)
  cache.set('a', 1)
  cache.set('b', 2)
  cache.set('c', 3)
  assert.equal(cache.get('a'), undefined)
  assert.equal(cache.get('b'), 2)
  assert.equal(cache.get('c'), 3)
})

test('setting a key again restarts its ttl', () => {
  const c = clock()
  const cache = new TtlCache<number>(100, c.now)
  cache.set('a', 1)
  c.advance(80)
  cache.set('a', 2)
  c.advance(80)
  assert.equal(cache.get('a'), 2)
})
