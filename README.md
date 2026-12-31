# algorithms-practice

Solved problems, each one with the tests that check it. Two languages, because TypeScript and Node are what I build with and Python is the other half of what I write.

The problems are the ones that keep coming up in real systems rather than the ones with a trick: a token bucket, an LRU cache, a dependency order with cycle detection, an idempotency store, retries with backoff, a semaphore, a ring buffer.

## Layout

```
python/       solution and test side by side, standard library only
typescript/   solution and test side by side, no build step
```

## Running them

Python, from the repository root:

```sh
python3 -m unittest discover -s python -p 'test_*.py' -t python
```

TypeScript, on Node 22.6 or newer, which runs the types directly:

```sh
node --experimental-strip-types --test typescript/*.test.ts
```

One problem is one commit: the solution and its test land together.
