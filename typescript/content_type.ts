export type MediaType = {
  type: string
  subtype: string
  parameters: Record<string, string>
}

/** Parse a Content-Type header: media type, parameters, quoted values, case folding. */
export function parseContentType(header: string | undefined): MediaType | null {
  if (!header) return null
  const text = header.trim()
  if (text.length === 0) return null

  const parts = splitOutsideQuotes(text, ';')
  const [type, subtype] = parts[0].trim().toLowerCase().split('/')
  if (!type || !subtype) return null

  const parameters: Record<string, string> = {}
  for (const part of parts.slice(1)) {
    const eq = part.indexOf('=')
    if (eq === -1) continue
    const name = part.slice(0, eq).trim().toLowerCase()
    if (name.length === 0) continue
    parameters[name] = unquote(part.slice(eq + 1).trim())
  }

  return { type, subtype, parameters }
}

function splitOutsideQuotes(text: string, separator: string): string[] {
  const out: string[] = []
  let current = ''
  let quoted = false
  for (let i = 0; i < text.length; i++) {
    const ch = text[i]
    if (ch === '"' && text[i - 1] !== '\\') quoted = !quoted
    if (ch === separator && !quoted) {
      out.push(current)
      current = ''
      continue
    }
    current += ch
  }
  out.push(current)
  return out
}

function unquote(value: string): string {
  if (value.length >= 2 && value.startsWith('"') && value.endsWith('"')) {
    return value.slice(1, -1).replace(/\\(.)/g, '$1')
  }
  return value
}
