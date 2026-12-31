/**
 * A fixed-size buffer that overwrites the oldest item when it fills.
 *
 * Useful for keeping the last N log lines, samples or metrics without letting
 * memory grow with traffic. `toArray` returns oldest first.
 */

export class RingBuffer<T> {
  readonly capacity: number
  private readonly items: Array<T | undefined>
  private start = 0
  private count = 0

  constructor(capacity: number) {
    if (!Number.isInteger(capacity) || capacity < 1) {
      throw new RangeError('capacity must be a positive integer')
    }
    this.capacity = capacity
    this.items = new Array<T | undefined>(capacity)
  }

  get size(): number {
    return this.count
  }

  get full(): boolean {
    return this.count === this.capacity
  }

  push(item: T): void {
    if (this.count < this.capacity) {
      this.items[(this.start + this.count) % this.capacity] = item
      this.count++
      return
    }
    this.items[this.start] = item
    this.start = (this.start + 1) % this.capacity
  }

  toArray(): T[] {
    const out: T[] = []
    for (let i = 0; i < this.count; i++) {
      out.push(this.items[(this.start + i) % this.capacity] as T)
    }
    return out
  }

  last(n: number): T[] {
    if (n <= 0) return []
    const all = this.toArray()
    return all.slice(Math.max(0, all.length - n))
  }
}
