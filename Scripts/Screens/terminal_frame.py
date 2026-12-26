from contextlib import contextmanager, redirect_stdout
from functools import lru_cache
import io
import re
import sys
import unicodedata

_ESCAPE = re.compile(r'\x1b\[[0-9;?]*[A-Za-z]|\x1b#[3456]')


@lru_cache(maxsize=1024)
def cell_width(char):
    if unicodedata.combining(char) or char in ('\ufe0f', '\ufe0e', '\u200d'):
        return 0
    if unicodedata.east_asian_width(char) in ('W', 'F'):
        return 2
    else:
        return 1


def fit_text(text, width):
    out, used, index = [], 0, 0
    while index < len(text):
        match = _ESCAPE.match(text, index) if text[index] == "\x1b" else None
        if match:
            if match.group().endswith('m'):
                out.append(match.group())
            index = match.end()
            continue
        char = text[index]
        if index + 1 < len(text) and text[index + 1] == '️':
            size = 2
        else:
            size = cell_width(char)
        if char in '\r\n' or used + size > width:
            break
        out.append(char)
        used += size
        index += 1
    return ''.join(out) + '\x1b[0m' + ' ' * max(0, width - used)


def render_ansi_title(lines, row, columns, accent):
    reset = '\x1b[0m'
    art = []
    for source in lines:
        cells, style, index = [], reset, 0
        while index < len(source):
            match = _ESCAPE.match(source, index)
            if match:
                token = match.group()
                if token.endswith('m'):
                    new_codes = []
                    for listed_value in token[2:-1].split(';'):
                        new_codes.append(int(listed_value or 0))
                    codes = new_codes
                    recolored = []
                    for code in codes:
                        if code in (31, 41):
                            recolored.extend((38 if code == 31 else 48, 2, *accent))
                        else:
                            recolored.append(code)
                    token = '\x1b[' + ';'.join(map(str, recolored)) + 'm'
                    # keep the source resets: 0;37 also clears a preceding
                    # colored background, unlike merely setting foreground.
                    if 0 in codes:
                        style = token
                    else:
                        style = style + token
                index = match.end()
            else:
                char = source[index]
                cells.append((char, reset if char == ' ' else style))
                index += 1
        while cells and cells[-1][0] == ' ':
            cells.pop()
        art.append(cells)

    width = min(columns, max((sum(cell_width(char) for char, _ in line)
                              for line in art), default=0))
    column = max(1, (columns - width) // 2 + 1)
    output = []
    for offset, cells in enumerate(art):
        output.append(f'\x1b[{row + offset};{column}H\x1b#5{reset}')
        used, previous_style = 0, reset
        for char, style in cells:
            size = cell_width(char)
            if used + size > columns:
                break
            if style != previous_style:
                output.append(style)
                previous_style = style
            output.append(char)
            used += size
        output.append(reset)
    return ''.join(output)


def compose_output(text, bounds=(1, 1, 36, 126)):
    top, left, bottom, right = bounds
    row = col = 1
    style = ''
    attributes = {}
    cells = {}
    index = 0
    while index < len(text):
        match = _ESCAPE.match(text, index) if text[index] == "\x1b" else None
        if match:
            token = match.group()
            if token.endswith('m'):
                new_codes = []
                for listed_c in token[2:-1].split(';'):
                    new_codes.append(int(listed_c or 0))
                codes = new_codes
                i = 0
                while i < len(codes):
                    code = codes[i]
                    if code == 0:
                        attributes.clear()
                    elif code in (38, 48) and i + 1 < len(codes):
                        if codes[i + 1] == 2:
                            count = 5
                        else:
                            count = 3
                        attributes['fg' if code == 38 else 'bg'] = '\x1b[' + ';'.join(map(str, codes[i:i+count])) + 'm'
                        i += count - 1
                    elif code in (39, 49):
                        attributes.pop('fg' if code == 39 else 'bg', None)
                    elif 30 <= code <= 37 or 90 <= code <= 97:
                        attributes['fg'] = f'\x1b[{code}m'
                    elif 40 <= code <= 47 or 100 <= code <= 107:
                        attributes['bg'] = f'\x1b[{code}m'
                    elif code in (22, 23, 24, 25, 27, 29):
                        for key in {22: (1, 2), 23: (3,), 24: (4,), 25: (5,), 27: (7,), 29: (9,)}[code]:
                            attributes.pop(key, None)
                    else:
                        attributes[code] = f'\x1b[{code}m'
                    i += 1
                style = ''.join(attributes.values())
            elif token.endswith(('H', 'f')):
                values = token[2:-1].split(';')
                row = int(values[0] or 1)
                if len(values) > 1:
                    col = int(values[1] or 1)
                else:
                    col = 1
            elif token.endswith('X'):
                count = int(token[2:-1] or 1)
                if top <= row <= bottom:
                    for x in range(max(left, col), min(right + 1, col + count)):
                        cells[row, x] = (' ', style)
            elif token.endswith('K'):
                mode = token[2:-1]
                if mode in ('1', '2'):
                    start = left
                else:
                    start = col
                if mode == '1':
                    end = col
                else:
                    end = right
                for x in range(max(left, start), min(right, end) + 1):
                    if top <= row <= bottom:
                        cells[row, x] = (' ', style)
            index = match.end()
            continue
        char = text[index]
        index += 1
        if char == '\n':
            row, col = row + 1, 1
            continue
        if char == '\r':
            col = 1
            continue
        if index < len(text) and text[index] == '️':
            size = 2
        else:
            size = cell_width(char)
        if size == 0:
            if (row, col - 1) in cells:
                glyph, previous_style = cells[row, col - 1]
                if not glyph and (row, col - 2) in cells:
                    key = (row, col - 2)
                    glyph, previous_style = cells[key]
                else:
                    key = (row, col - 1)
                cells[key] = (glyph + char, previous_style)
            continue
        if top <= row <= bottom and left <= col and col + size - 1 <= right:
            # remove an overwritten wide glyph as a whole.
            if cells.get((row, col), ('x', ''))[0] == '':
                cells[row, col - 1] = (' ', '')
            if cells.get((row, col + 1), ('x', ''))[0] == '':
                cells[row, col + 1] = (' ', '')
            cells[row, col] = (char, style)
            if size == 2:
                cells[row, col + 1] = ('', style)
        col += size
    out = []
    last_row = last_col = None
    last_style = None
    for (row, col), (char, style) in sorted(cells.items()):
        if not char:
            continue
        if row != last_row or col != last_col:
            out.append(f'\x1b[{row};{col}H')
        if style != last_style:
            out.append('\x1b[0m' + style)
            last_style = style
        if '\ufe0f' in char and cells.get((row, col + 1), ('x', ''))[0] == '':
            # where it only gets one cell, the other could keep an old emoji.
            out.append(f'  \x1b[{row};{col}H')
        out.append(char)
        width = cell_width(char) if len(char) == 1 else sum(cell_width(c) for c in char)
        last_row, last_col = row, col + width
        # some terminals advance only one cell for emoji presentation symbols.
        # pin the following text so that difference cannot shift the row border.
        if '\ufe0f' in char:
            last_col = None
    return ''.join(out) + '\x1b[0m'


@contextmanager
def terminal_frame(bounds=(1, 1, 36, 126), synchronized=True):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        yield
    output = compose_output(buffer.getvalue(), bounds)
    if synchronized:
        output = '\x1b[?2026h' + output + '\x1b[?2026l'
    sys.stdout.write(output)
    sys.stdout.flush()


# Absolute cursor moves and disabled autowrap let us use the final cell.
MAX_ROWS, MAX_COLUMNS = 36, 126
_TOKENS = re.compile(
    r'\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]|'
    r'\x1b#[3456]|\x1b.|[^\x00-\x1f]+|.', re.S
)


class GameViewport:
    """Track logical overflow across print calls without scrolling the terminal."""

    def __init__(self, rows=MAX_ROWS, columns=MAX_COLUMNS):
        self.rows = min(rows, MAX_ROWS)
        self.columns = min(columns, MAX_COLUMNS)
        self.row = self.col = 1
        self.double = set()
        self.pending = ''

    def render(self, text):
        text = self.pending + text
        self.pending = ''
        out = []
        for match in _TOKENS.finditer(text):
            token = match.group()
            if token.startswith('\x1b') and token in ('\x1b', '\x1b[', '\x1b]', '\x1b#'):
                self.pending = text[match.start():]
                break
            if token in ('\n', '\r', '\b', '\t'):
                if token == '\n':
                    self.row += 1
                    self.col = 1
                elif token == '\r':
                    self.col = 1
                elif token == '\t':
                    self.col += 8 - (self.col - 1) % 8
                else:
                    self.col = max(1, self.col - 1)
            elif token.startswith('\x1b[') and token[-1] in 'HfABCDEFGd' and '?' not in token:
                args = token[2:-1].split(';')
                n = max(1, int(args[0] or 1))
                op = token[-1]
                if op in 'Hf':
                    self.row = n
                    self.col = max(1, int(args[1] or 1)) if len(args) > 1 else 1
                elif op == 'G':
                    self.col = n
                elif op == 'd':
                    self.row = n
                elif op in 'CD':
                    self.col = max(1, self.col + (n if op == 'C' else -n))
                else:
                    self.row = max(1, self.row + (n if op in 'BE' else -n))
                    if op in 'EF':
                        self.col = 1
            elif token.startswith('\x1b#'):
                if self.row <= self.rows:
                    if token == '\x1b#5':
                        self.double.discard(self.row)
                    else:
                        self.double.add(self.row)
                    out.append(token)
                continue
            elif token in ('\x1b[?7h', '\x1bD', '\x1bE', '\x1bM') or (
                    token.startswith('\x1b[') and token[-1] in 'STLM'):
                continue
            elif token.startswith('\x1b[') and token[-1] in 'KX':
                remaining = self.columns // (2 if self.row in self.double else 1) - self.col + 1
                if self.row <= self.rows and remaining > 0:
                    if token in ('\x1b[1K', '\x1b[2K'):
                        out.append('\x1b[1K')
                    if token != '\x1b[1K':
                        count = int(token[2:-1] or 1) if token.endswith('X') else remaining
                        out.append(f'\x1b[{min(count, remaining)}X')
                continue
            elif token[0] < ' ':
                if token == '\x1bc':
                    self.row = self.col = 1
                    self.double.clear()
                    out.append(token + '\x1b[?7l')
                elif token.startswith('\x1b') or token == '\a':
                    out.append(token)
                continue
            else:
                limit = self.columns // (2 if self.row in self.double else 1)
                end = 0
                for index, char in enumerate(token):
                    width = 2 if token.startswith('\ufe0f', index + 1) else cell_width(char)
                    self.col += width
                    if self.col <= limit + 1:
                        end = index + 1
                if self.row <= self.rows and end:
                    out.append(token[:end])
                continue
            if self.row <= self.rows and self.col <= self.columns:
                out.append(f'\x1b[{self.row};{self.col}H')
        return ''.join(out)
