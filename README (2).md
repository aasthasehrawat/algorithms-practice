# algorithms-practice

Solved problems, each one with the tests that check it. Two languages, because TypeScript and Node are what I build with and Python is the other half of what I write.

The problems are the ones that keep coming up in real systems rather than the ones with a trick. Nothing here needs a framework: the Python is standard library only and the TypeScript runs straight off the file on Node.

## Python

| Problem | What the tests pin |
| --- | --- |
| [token_bucket](python/token_bucket.py) | Refills on a fake clock, refuses once the bucket is empty |
| [sliding_window_limiter](python/sliding_window_limiter.py) | A window that slides instead of resetting on the minute |
| [lru_cache](python/lru_cache.py) | O(1) reads, writes and evictions, with sentinels at both ends |
| [lfu_cache](python/lfu_cache.py) | Evicts the least used, ties go to the oldest key |
| [bloom_filter](python/bloom_filter.py) | No false negatives, and the false positive rate it was sized for |
| [consistent_hash](python/consistent_hash.py) | Removing a node moves only that node's keys |
| [dependency_order](python/dependency_order.py) | A valid order, and a cycle reported instead of a hang |
| [idempotency_store](python/idempotency_store.py) | A repeated key returns the first result, a concurrent one waits |
| [merge_intervals](python/merge_intervals.py) | Overlaps and touching ranges collapse, gaps do not |
| [top_k](python/top_k.py) | The k most frequent words, ties broken predictably |
| [search_rotated](python/search_rotated.py) | Binary search across the rotation point |
| [union_find](python/union_find.py) | Path compression and union by size over a thousand nodes |
| [dijkstra](python/dijkstra.py) | The cheaper indirect route, and a negative edge rejected |
| [trie](python/trie.py) | Prefixes, complete words only, and a bounded walk |
| [csv_line](python/csv_line.py) | Quoted commas, doubled quotes, and an unterminated field |
| [utf8_truncate](python/utf8_truncate.py) | Cuts to a byte budget without splitting a codepoint |
| [retry_after](python/retry_after.py) | Both header forms, delay or date, past dates clamp to zero |
| [base62](python/base62.py) | Short ids that round trip across the range |
| [parse_duration](python/parse_duration.py) | "1h30m" to seconds, out-of-order units refused |
| [snowflake](python/snowflake.py) | Time-ordered ids, sequence rollover, a clock that goes backwards |
| [cidr](python/cidr.py) | Membership, family mismatch, and the longest prefix that matches |
| [pagination](python/pagination.py) | Limit and offset from query strings, clamped rather than trusted |
| [semver](python/semver.py) | The spec's ordering, prerelease before release, build ignored |
| [url_query](python/url_query.py) | Repeated keys, a key with no value, escaping that round trips |
| [backoff_jitter](python/backoff_jitter.py) | Full and equal jitter, the cap, and the same seed giving the same delays |

## TypeScript

| Problem | What the tests pin |
| --- | --- |
| [circuit_breaker](typescript/circuit_breaker.ts) | Opens on repeated failure, lets one probe through after the cooldown |
| [retry](typescript/retry.ts) | Backoff between attempts and a give-up point |
| [semaphore](typescript/semaphore.ts) | Never more than n holders, queued callers resume in order |
| [ring_buffer](typescript/ring_buffer.ts) | Overwrites the oldest entry and reports what it dropped |
| [debounce](typescript/debounce.ts) | One call per burst, plus cancel and flush |
| [deep_equal](typescript/deep_equal.ts) | Nested values, dates and NaN |
| [priority_queue](typescript/priority_queue.ts) | Binary heap order, ties, and pops after the heap empties |
| [ttl_cache](typescript/ttl_cache.ts) | Expiry on a fake clock, plus the oldest-key eviction at the limit |
| [batcher](typescript/batcher.ts) | One load per tick, duplicate keys shared, a failed load rejects the batch |
| [stable_stringify](typescript/stable_stringify.ts) | Same string for equal values whatever the key order |
| [async_queue](typescript/async_queue.ts) | Never more than n at once, a failure frees its slot, onIdle drains |
| [single_flight](typescript/single_flight.ts) | Concurrent calls share one load, a rejection reaches every waiter and is not cached |
| [http_range](typescript/http_range.ts) | Suffix and open-ended ranges, clamping at the end, 416 past it |
| [content_type](typescript/content_type.ts) | Media type and parameters, quoted values, escaped quotes |
| [json_pointer](typescript/json_pointer.ts) | RFC 6901 walks, escaped tokens, index rules |
| [mutex](typescript/mutex.ts) | One holder, waiters in order, a timeout, and a double release that frees nothing |

## Running them

Both suites run on every push in CI. Locally, from the repository root:

```sh
python3 -m unittest discover -s python -p 'test_*.py' -t python
node --experimental-strip-types --test typescript/*.test.ts
```

Node 22.6 or newer runs the TypeScript directly, so there is no build step and no dependencies to install.

One problem is one commit: the solution and its test land together.
