export class PriorityQueue<T> {
  private heap: Array<{ item: T; priority: number }> = []

  get size(): number {
    return this.heap.length
  }

  push(item: T, priority: number): void {
    this.heap.push({ item, priority })
    let i = this.heap.length - 1
    while (i > 0) {
      const parent = (i - 1) >> 1
      if (this.heap[parent].priority <= this.heap[i].priority) break
      this.swap(i, parent)
      i = parent
    }
  }

  peek(): T | undefined {
    return this.heap[0]?.item
  }

  pop(): T | undefined {
    if (this.heap.length === 0) return undefined
    const top = this.heap[0]
    const last = this.heap.pop() as { item: T; priority: number }
    if (this.heap.length > 0) {
      this.heap[0] = last
      this.siftDown(0)
    }
    return top.item
  }

  private siftDown(start: number): void {
    let i = start
    const n = this.heap.length
    for (;;) {
      const left = i * 2 + 1
      const right = left + 1
      let smallest = i
      if (left < n && this.heap[left].priority < this.heap[smallest].priority) smallest = left
      if (right < n && this.heap[right].priority < this.heap[smallest].priority) smallest = right
      if (smallest === i) return
      this.swap(i, smallest)
      i = smallest
    }
  }

  private swap(a: number, b: number): void {
    const tmp = this.heap[a]
    this.heap[a] = this.heap[b]
    this.heap[b] = tmp
  }
}
