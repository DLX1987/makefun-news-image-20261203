import os
import struct
import zlib

W = H = 1024

FONT = {
    'A': ['01110','10001','10001','11111','10001','10001','10001'],
    'B': ['11110','10001','10001','11110','10001','10001','11110'],
    'C': ['01110','10001','10000','10000','10000','10001','01110'],
    'D': ['11100','10010','10001','10001','10001','10010','11100'],
    'E': ['11111','10000','10000','11110','10000','10000','11111'],
    'F': ['11111','10000','10000','11110','10000','10000','10000'],
    'G': ['01110','10001','10000','10111','10001','10001','01111'],
    'H': ['10001','10001','10001','11111','10001','10001','10001'],
    'I': ['01110','00100','00100','00100','00100','00100','01110'],
    'J': ['00111','00010','00010','00010','00010','10010','01100'],
    'K': ['10001','10010','10100','11000','10100','10010','10001'],
    'L': ['10000','10000','10000','10000','10000','10000','11111'],
    'M': ['10001','11011','10101','10101','10001','10001','10001'],
    'N': ['10001','11001','10101','10011','10001','10001','10001'],
    'O': ['01110','10001','10001','10001','10001','10001','01110'],
    'P': ['11110','10001','10001','11110','10000','10000','10000'],
    'Q': ['01110','10001','10001','10001','10101','10010','01101'],
    'R': ['11110','10001','10001','11110','10100','10010','10001'],
    'S': ['01111','10000','10000','01110','00001','00001','11110'],
    'T': ['11111','00100','00100','00100','00100','00100','00100'],
    'U': ['10001','10001','10001','10001','10001','10001','01110'],
    'V': ['10001','10001','10001','10001','10001','01010','00100'],
    'W': ['10001','10001','10001','10101','10101','10101','01010'],
    'X': ['10001','01010','00100','00100','00100','01010','10001'],
    'Y': ['10001','01010','00100','00100','00100','00100','00100'],
    'Z': ['11111','00001','00010','00100','01000','10000','11111'],
    '0': ['01110','10001','10011','10101','11001','10001','01110'],
    '1': ['00100','01100','00100','00100','00100','00100','01110'],
    '2': ['01110','10001','00001','00110','01000','10000','11111'],
    '3': ['11110','00001','00001','01110','00001','00001','11110'],
    '4': ['00010','00110','01010','10010','11111','00010','00010'],
    '5': ['11111','10000','11110','00001','00001','10001','01110'],
    '6': ['01110','10000','10000','11110','10001','10001','01110'],
    '7': ['11111','00001','00010','00100','01000','01000','01000'],
    '8': ['01110','10001','10001','01110','10001','10001','01110'],
    '9': ['01110','10001','10001','01111','00001','00001','01110'],
    ' ': ['00000'] * 7,
    '-': ['00000','00000','00000','01110','00000','00000','00000'],
    '/': ['00001','00010','00010','00100','01000','01000','10000'],
    ':': ['00000','00100','00000','00000','00000','00100','00000'],
    '.': ['00000','00000','00000','00000','00000','00110','00110'],
    ',': ['00000','00000','00000','00000','00110','00100','01000'],
    "'": ['00100','00100','01000','00000','00000','00000','00000'],
    '+': ['00000','00100','00100','01110','00100','00100','00000'],
}

pixels = bytearray(W * H * 3)

def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pixels[i:i+3] = bytes(color)

def rect(x, y, w, h, color):
    for yy in range(max(0, y), min(H, y + h)):
        base = yy * W * 3
        for xx in range(max(0, x), min(W, x + w)):
            i = base + xx * 3
            pixels[i:i+3] = bytes(color)

def circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, color)

def line(x1, y1, x2, y2, color, thick=3):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for s in range(steps + 1):
        x = x1 + (x2 - x1) * s // steps
        y = y1 + (y2 - y1) * s // steps
        rect(x - thick // 2, y - thick // 2, thick, thick, color)

def text(x, y, s, color, scale=3, tracking=2):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(cx + gx * scale, y + gy * scale, scale, scale, color)
        cx += (5 + tracking) * scale
    return cx

def wrap(s, max_chars):
    words = s.upper().split()
    lines, cur = [], ''
    for word in words:
        nxt = word if not cur else cur + ' ' + word
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def panel(x, y, w, h, title, body, accent, icon):
    rect(x, y, w, h, (24, 31, 52))
    rect(x, y, w, 10, accent)
    rect(x + 18, y + 22, 74, 74, (13, 18, 34))
    icon(x + 55, y + 59, accent)
    text(x + 110, y + 28, title, (247, 243, 232), scale=3, tracking=1)
    yy = y + 116
    for ln in wrap(body, 24)[:4]:
        text(x + 22, yy, ln, (185, 192, 216), scale=2, tracking=1)
        yy += 22

def icon_city(cx, cy, c):
    rect(cx - 24, cy - 8, 14, 30, c); rect(cx - 6, cy - 24, 16, 46, c); rect(cx + 14, cy - 14, 12, 36, c)
    line(cx - 28, cy - 28, cx + 28, cy + 18, (255, 123, 123), 4)

def icon_doc(cx, cy, c):
    rect(cx - 18, cy - 26, 36, 52, c); rect(cx - 10, cy - 12, 20, 4, (13,18,34)); rect(cx - 10, cy + 2, 20, 4, (13,18,34)); rect(cx - 10, cy + 16, 14, 4, (13,18,34))

def icon_chip(cx, cy, c):
    rect(cx - 22, cy - 22, 44, 44, c); rect(cx - 10, cy - 10, 20, 20, (13,18,34))
    for d in (-28, -10, 10, 28):
        line(cx + d, cy - 34, cx + d, cy - 22, c, 3); line(cx + d, cy + 22, cx + d, cy + 34, c, 3)

def icon_vote(cx, cy, c):
    rect(cx - 26, cy - 6, 52, 30, c); line(cx - 18, cy - 18, cx - 4, cy + 4, (247,243,232), 5); line(cx - 4, cy + 4, cx + 22, cy - 26, (247,243,232), 5)

def icon_wave(cx, cy, c):
    for i in range(3):
        yy = cy - 18 + i * 18
        line(cx - 30, yy, cx - 10, yy - 8, c, 4); line(cx - 10, yy - 8, cx + 10, yy + 8, c, 4); line(cx + 10, yy + 8, cx + 30, yy, c, 4)

def icon_sun(cx, cy, c):
    circle(cx, cy, 18, c)
    for dx, dy in [(0,-34),(0,34),(-34,0),(34,0),(-24,-24),(24,-24),(-24,24),(24,24)]:
        line(cx + dx // 2, cy + dy // 2, cx + dx, cy + dy, c, 4)

# Background: deep newsroom blue with a subtle globe grid.
rect(0, 0, W, H, (10, 14, 28))
for x in range(0, W, 64):
    line(x, 0, x, H, (18, 25, 46), 1)
for y in range(0, H, 64):
    line(0, y, W, y, (18, 25, 46), 1)
circle(820, 150, 150, (18, 35, 66))
circle(820, 150, 104, (23, 48, 88))
line(716, 150, 924, 150, (77, 116, 180), 3)
line(820, 46, 820, 254, (77, 116, 180), 3)

text(48, 44, 'DEC 3 2026', (255, 209, 102), scale=5, tracking=2)
text(48, 96, 'WORLD IN ONE FRAME', (247, 243, 232), scale=5, tracking=2)
text(50, 150, 'WAR PRESSURE / POWER SHIFTS / TECH SCRUTINY', (185, 192, 216), scale=2, tracking=1)
rect(48, 184, 928, 4, (255, 209, 102))

panel(48, 214, 452, 218, 'KYIV HIT', 'Russian strikes damage German embassy as war risk spreads', (255, 123, 123), icon_city)
panel(524, 214, 452, 218, 'US FILES VOTE', 'Epstein files bill clears Congress and heads to president', (126, 224, 129), icon_doc)
panel(48, 456, 452, 218, 'CHIP HEARING', 'Nvidia chief faces Senate questions on chips reaching China', (255, 209, 102), icon_chip)
panel(524, 456, 452, 218, 'ISRAEL SHIFT', 'Eisenkot nears government without Netanyahu', (119, 200, 255), icon_vote)
panel(48, 698, 452, 218, 'SEA TRAGEDY', 'Migrant boat sinks off Mauritania; many feared dead', (94, 234, 212), icon_wave)
panel(524, 698, 452, 218, 'CLIMATE STRAIN', 'Nepal flood toll rises; Botswana elephants die in drought', (244, 164, 96), icon_sun)

text(48, 952, 'ONE DAY: CONFLICT, ACCOUNTABILITY, AI POWER, MIGRATION, CLIMATE', (247, 243, 232), scale=2, tracking=1)
text(48, 982, 'SOURCES LISTED IN README', (185, 192, 216), scale=2, tracking=1)

raw = b''.join(b'\x00' + bytes(pixels[y * W * 3:(y + 1) * W * 3]) for y in range(H))

def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)

png = b'\x89PNG\r\n\x1a\n'
png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
png += chunk(b'IDAT', zlib.compress(raw, 9))
png += chunk(b'IEND', b'')

out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, 'entry.png')
with open(out_path, 'wb') as f:
    f.write(png)
try:
    os.chmod(out_path, 0o644)
except OSError:
    pass
print('entry.png written:', len(png), 'bytes')
