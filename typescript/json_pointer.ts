/** Resolve an RFC 6901 JSON pointer against a parsed document. */
export function resolvePointer(document: unknown, pointer: string): unknown {
  if (pointer === '') return document
  if (!pointer.startsWith('/')) throw new PointerError(`pointer must start with /: ${pointer}`)

  let current: unknown = document
  for (const raw of pointer.slice(1).split('/')) {
    const token = raw.replace(/~1/g, '/').replace(/~0/g, '~')
    if (Array.isArray(current)) {
      if (!/^(0|[1-9]\d*)$/.test(token)) throw new PointerError(`not an array index: ${token}`)
      const index = Number(token)
      if (index >= current.length) throw new PointerError(`index out of range: ${token}`)
      current = current[index]
      continue
    }
    if (current !== null && typeof current === 'object') {
      if (!Object.hasOwn(current, token)) throw new PointerError(`no such member: ${token}`)
      current = (current as Record<string, unknown>)[token]
      continue
    }
    throw new PointerError(`cannot step into ${typeof current} at ${token}`)
  }
  return current
}

export class PointerError extends Error {
  constructor(message: string) {
    super(message)
    this.name = 'PointerError'
  }
}
