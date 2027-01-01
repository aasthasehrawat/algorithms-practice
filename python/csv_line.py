from typing import List


def parse_line(line: str) -> List[str]:
    """Split one CSV record into fields, honouring quotes and doubled quotes."""
    fields: List[str] = []
    field: List[str] = []
    in_quotes = False
    i = 0
    while i < len(line):
        ch = line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue
                in_quotes = False
                i += 1
                continue
            field.append(ch)
            i += 1
            continue
        if ch == '"':
            in_quotes = True
        elif ch == ',':
            fields.append(''.join(field))
            field = []
        else:
            field.append(ch)
        i += 1
    if in_quotes:
        raise ValueError(f"unterminated quoted field: {line!r}")
    fields.append(''.join(field))
    return fields
