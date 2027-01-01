export type ByteRange = { start: number; end: number }

/**
 * Parse a Range header against a known size. Returns null when the header is absent or
 * unreadable, and throws RangeNotSatisfiableError when it asks for bytes past the end.
 */
export function parseRange(header: string | undefined, size: number): ByteRange[] | null {
  if (!header) return null
  const match = /^bytes=(.+)$/.exec(header.trim())
  if (!match) return null

  const ranges: ByteRange[] = []
  for (const part of match[1].split(',')) {
    const spec = part.trim()
    const dash = spec.indexOf('-')
    if (dash === -1) return null

    const first = spec.slice(0, dash).trim()
    const second = spec.slice(dash + 1).trim()

    if (first === '') {
      const suffix = Number(second)
      if (!Number.isInteger(suffix) || suffix <= 0) return null
      ranges.push({ start: Math.max(0, size - suffix), end: size - 1 })
      continue
    }

    const start = Number(first)
    if (!Number.isInteger(start) || start < 0) return null
    if (start >= size) throw new RangeNotSatisfiableError(start, size)

    const end = second === '' ? size - 1 : Number(second)
    if (!Number.isInteger(end) || end < start) return null
    ranges.push({ start, end: Math.min(end, size - 1) })
  }
  return ranges
}

export class RangeNotSatisfiableError extends Error {
  readonly start: number
  readonly size: number

  constructor(start: number, size: number) {
    super(`range start ${start} is past the end of a ${size} byte body`)
    this.name = 'RangeNotSatisfiableError'
    this.start = start
    this.size = size
  }
}
