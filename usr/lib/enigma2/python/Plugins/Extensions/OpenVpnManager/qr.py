# -*- coding: utf-8 -*-
"""OpenVpnManager - a QR code for a short address (up to 78 characters), written as a PNG picture.

Always version 4 with error correction L (ISO/IEC 18004): 33x33 modules, one block of 80 + 20 bytes. No imports of Enigma2.
"""
import struct
import zlib

SIZE, DATA, ECC = 33, 80, 20
WHITE, BLACK = b"\xff" * 4, b"\x00\x00\x00\xff"


def _tables():
    exp, log, x = [0] * 512, [0] * 256, 1
    for i in range(255):
        exp[i] = exp[i + 255] = x
        log[x] = i
        x = x << 1 ^ (0x11D if x & 0x80 else 0)
    return exp, log


def _correction(data):
    exp, log = _tables()
    gen = [1]
    for i in range(ECC):
        nxt = gen + [0]
        for k, g in enumerate(gen):
            if g:
                nxt[k + 1] ^= exp[log[g] + i]
        gen = nxt
    rest = list(data) + [0] * ECC
    for i in range(len(data)):
        if rest[i]:
            f = log[rest[i]]
            for k in range(1, ECC + 1):
                if gen[k]:
                    rest[i + k] ^= exp[log[gen[k]] + f]
    return rest[-ECC:]


def _codewords(text):
    raw = text.encode("utf-8")
    if len(raw) > DATA - 2:
        raise ValueError("too long for this QR code")
    bits = "0100" + format(len(raw), "08b") + "".join(format(b, "08b") for b in raw) + "0000"
    bits += "0" * (-len(bits) % 8)
    out = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    pad = (0xEC, 0x11)
    out = out[:DATA] + [pad[i % 2] for i in range(DATA - len(out))]
    return out + _correction(out)


def matrix(text):
    """Rows of True (dark) and False."""
    m = [[None] * SIZE for _r in range(SIZE)]

    def square(cy, cx, rings):
        r = len(rings) - 1
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if 0 <= y < SIZE and 0 <= x < SIZE:
                    m[y][x] = rings[max(abs(y - cy), abs(x - cx))]
    for cy, cx in ((3, 3), (3, SIZE - 4), (SIZE - 4, 3)):
        square(cy, cx, (True, True, False, True, False))
    square(26, 26, (True, False, True))
    for i in range(8, SIZE - 8):
        m[6][i] = m[i][6] = i % 2 == 0
    m[SIZE - 8][8] = True
    # format: correction L, mask 0, with its BCH code
    value = 0b01000
    rest = value << 10
    for i in range(4, -1, -1):
        if rest >> (i + 10) & 1:
            rest ^= 0x537 << i
    fmt = (value << 10 | rest) ^ 0x5412
    first = [(8, x) for x in (0, 1, 2, 3, 4, 5, 7, 8)] + [(y, 8) for y in (7, 5, 4, 3, 2, 1, 0)]
    second = [(SIZE - 1 - i, 8) for i in range(7)] + [(8, SIZE - 8 + i) for i in range(8)]
    for i in range(15):
        for y, x in (first[i], second[i]):
            m[y][x] = bool(fmt >> (14 - i) & 1)
    bits = "".join(format(b, "08b") for b in _codewords(text))
    n, up = 0, True
    for right in (list(range(SIZE - 1, 6, -2)) + [5, 3, 1]):
        for step in range(SIZE):
            y = SIZE - 1 - step if up else step
            for x in (right, right - 1):
                if m[y][x] is None:
                    bit = bits[n] == "1" if n < len(bits) else False
                    m[y][x] = bit != ((x + y) % 2 == 0)
                    n += 1
        up = not up
    return m


def png(text, path, scale=14, border=4):
    rows = matrix(text)
    width = (SIZE + 2 * border) * scale
    white = b"\x00" + b"\xff" * 4 * width
    raw = [white] * (border * scale)
    for r in rows:
        line = b"\x00" + WHITE * border * scale + b"".join((BLACK if c else WHITE) * scale for c in r) + \
            WHITE * border * scale
        raw += [line] * scale
    raw += [white] * (border * scale)

    def chunk(kind, data):
        return struct.pack("!I", len(data)) + kind + data + struct.pack("!I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack("!IIBBBBB", width, width, 8, 6, 0, 0, 0)) +
                chunk(b"IDAT", zlib.compress(b"".join(raw), 9)) + chunk(b"IEND", b""))
