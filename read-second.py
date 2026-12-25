"""A second reader for flower.jpg, written from the description in the README and nothing else.

    python read-second.py flower.jpg              through the pixels, a few seconds, needs numpy and Pillow
    python read-second.py flower.jpg --direct     from the file's own numbers, about two minutes, needs numpy

--direct decodes the JPEG's Huffman data itself and stops at the quantized DCT coefficients, baseline or
progressive. The other way opens the picture like any program would, takes the brightness and goes back to
the coefficients with a DCT. Both should end at the same SHA-256.
"""
import hashlib
import io
import sys
import zlib

import numpy as np

WEIGHTS = 638976
SHA256 = "c5eec640fe2d67322d0d941c1519bc04d019a273829678097e3fc5f20a696142"

# (vertical frequency, horizontal frequency) of the coefficients that carry 3, 2 and 1 bits
CARRY = [
    (3, [(0, 3), (2, 2), (3, 1), (4, 0), (1, 3)]),
    (2, [(0, 4), (2, 3), (3, 2), (4, 1), (5, 0), (1, 4), (3, 3), (4, 2), (5, 1), (0, 5), (2, 4), (0, 6), (3, 4), (6, 0)]),
    (1, [(1, 5), (1, 7), (2, 5), (2, 7), (4, 3), (5, 2), (0, 7), (1, 6), (3, 7), (5, 3), (6, 1)]),
]

# position in the zigzag order -> row * 8 + column
ZIGZAG = sorted(range(64), key=lambda i: (i // 8 + i % 8, i // 8 if (i // 8 + i % 8) % 2 else i % 8))


def unpack(coefficients):
    """The weights and the JSON out of an array of 8x8 blocks, left to right, top to bottom."""
    blocks = coefficients.reshape(-1, 8, 8)
    bits = []
    for width, places in CARRY:
        for row, column in places:
            value = blocks[:, row, column] & ((1 << width) - 1)  # modulo 2^width, so -1 becomes 3 or 7
            bits += [(value >> k) & 1 for k in range(width - 1, -1, -1)]
    data = np.packbits(np.stack(bits, 1).astype(np.uint8).reshape(-1)).tobytes()
    length = int.from_bytes(data[:4], "big")
    raw = zlib.decompress(data[4:4 + length], -15)
    planes = np.frombuffer(raw[:4 * WEIGHTS], np.uint8).reshape(4, WEIGHTS)
    return planes.T.tobytes(), raw[4 * WEIGHTS:]


def through_pixels(jpeg):
    from PIL import Image
    picture = Image.open(io.BytesIO(jpeg))
    table = np.array(picture.quantization[0]).reshape(8, 8)
    picture.draft("L", picture.size)  # brightness only, straight from the decoder
    y = np.asarray(picture.convert("L"), np.float32) - 128
    rows, columns = y.shape[0] // 8, y.shape[1] // 8
    blocks = y[:rows * 8, :columns * 8].reshape(rows, 8, columns, 8).transpose(0, 2, 1, 3)
    dct = np.array([[(0.125 ** 0.5 if u == 0 else 0.5) * np.cos((2 * x + 1) * u * np.pi / 16) for x in range(8)] for u in range(8)], np.float32)
    return np.rint(dct @ blocks @ dct.T / table).astype(np.int32)


def huffman(counts, symbols):
    """Table from the next 16 bits to (code length << 8 | symbol)."""
    table, code, k = [0] * 65536, 0, 0
    for length in range(1, 17):
        for _ in range(counts[length - 1]):
            first, many = code << (16 - length), 1 << (16 - length)
            table[first:first + many] = [length << 8 | symbols[k]] * many
            code, k = code + 1, k + 1
        code <<= 1
    return table


def direct(jpeg):
    """Quantized brightness coefficients, read from the entropy-coded data."""
    tables, restart, at = {}, 0, 2
    while True:
        marker, size = jpeg[at + 1], int.from_bytes(jpeg[at + 2:at + 4], "big")
        part, at = jpeg[at + 4:at + 2 + size], at + 2 + size
        if marker == 0xC4:
            while part:
                counts = list(part[1:17])
                tables[part[0]] = huffman(counts, part[17:17 + sum(counts)])
                part = part[17 + sum(counts):]
        elif marker == 0xDD:
            restart = int.from_bytes(part[:2], "big")
        elif marker in (0xC0, 0xC1, 0xC2):
            progressive = marker == 0xC2
            height, width = int.from_bytes(part[1:3], "big"), int.from_bytes(part[3:5], "big")
            parts = [(part[6 + 3 * i], part[7 + 3 * i] >> 4, part[7 + 3 * i] & 15) for i in range(part[5])]
            most_h, most_v = max(h for _, h, _ in parts), max(v for _, _, v in parts)
            across, down = -(-width // (8 * most_h)), -(-height // (8 * most_v))
            sampling = {c: (h, v) for c, h, v in parts}
            store = {c: [0] * (64 * across * h * down * v) for c, h, v in parts}
        elif marker == 0xDA:
            count = part[0]
            scan = [(part[1 + 2 * i], part[2 + 2 * i] >> 4, part[2 + 2 * i] & 15) for i in range(count)]
            first, last, high, low = part[1 + 2 * count], part[2 + 2 * count], part[3 + 2 * count] >> 4, part[3 + 2 * count] & 15
            # cut the data at the restart markers and find where the scan ends
            pieces, begin, k = [], at, at
            while True:
                k = jpeg.index(b"\xff", k)
                if jpeg[k + 1] == 0:
                    k += 2
                elif 0xD0 <= jpeg[k + 1] <= 0xD7:
                    pieces.append(jpeg[begin:k])
                    begin = k = k + 2
                else:
                    pieces.append(jpeg[begin:k])
                    break
            at = k
            if count == 1:
                c = scan[0][0]
                h, v = sampling[c]
                wide, tall = -(-(-(-width * h // most_h)) // 8), -(-(-(-height * v // most_v)) // 8)
                order = [[(0, y * across * h + x)] for y in range(tall) for x in range(wide)]
            else:
                order = [[(i, (my * sampling[c][1] + y) * across * sampling[c][0] + mx * sampling[c][0] + x)
                          for i, (c, _, _) in enumerate(scan) for y in range(sampling[c][1]) for x in range(sampling[c][0])]
                         for my in range(down) for mx in range(across)]
            every = restart or len(order)
            for i, piece in enumerate(pieces):
                read_scan(piece.replace(b"\xff\x00", b"\xff"), order[i * every:(i + 1) * every], scan, store, tables, first, last, high, low, progressive)
            if jpeg[at + 1] == 0xD9:
                c, h, v = parts[0]
                return np.array(store[c], np.int32).reshape(down * v, across * h, 8, 8)[:-(-height // 8), :-(-width // 8)]


def read_scan(data, order, scan, store, tables, first, last, high, low, progressive):
    a = np.frombuffer(data + b"\xff" * 8, np.uint8).astype(np.uint64)
    window = ((a[:-4] << 32) | (a[1:-3] << 24) | (a[2:-2] << 16) | (a[3:-1] << 8) | a[4:]).tolist()  # 40 bits from every byte
    bit, skip, dc, one = 0, 0, [0] * len(scan), 1 << low

    def take(n):
        nonlocal bit
        value = (window[bit >> 3] >> (40 - (bit & 7) - n)) & ((1 << n) - 1)
        bit += n
        return value

    def symbol(table):
        nonlocal bit
        entry = table[(window[bit >> 3] >> (24 - (bit & 7))) & 65535]
        bit += entry >> 8
        return entry & 255

    def signed(n):
        value = take(n)
        return value if value >> (n - 1) else value - (1 << n) + 1

    for group in order:
        for i, block in group:
            c, dc_table, ac_table = scan[i]
            out, base, k = store[c], block * 64, first
            if first == 0:
                if high:  # one more bit of a DC value
                    if take(1):
                        out[base] |= one
                    continue
                n = symbol(tables[dc_table])
                if n:
                    dc[i] += signed(n)
                out[base] = dc[i] << low
                k = 1
            if last == 0:
                continue
            table = tables[16 | ac_table]
            if not high:
                if skip:
                    skip -= 1
                    continue
                while k <= last:
                    s = symbol(table)
                    run, n = s >> 4, s & 15
                    if n:
                        k += run
                        out[base + ZIGZAG[k]] = signed(n) << low
                        k += 1
                    elif run == 15:
                        k += 16
                    else:
                        if progressive:
                            skip = (1 << run) - 1 + (take(run) if run else 0)
                        break
                continue
            # progressive: one more bit of the AC values
            if not skip:
                while k <= last:
                    s = symbol(table)
                    run, new = s >> 4, 0
                    if s & 15:
                        new = one if take(1) else -one
                    elif run < 15:
                        skip = (1 << run) + (take(run) if run else 0)
                        break
                    while k <= last:
                        p = base + ZIGZAG[k]
                        k += 1
                        if out[p]:
                            if take(1) and not abs(out[p]) & one:
                                out[p] += one if out[p] > 0 else -one
                        elif run:
                            run -= 1
                        else:
                            if new:
                                out[p] = new
                            break
            if skip:
                while k <= last:
                    p = base + ZIGZAG[k]
                    k += 1
                    if out[p] and take(1) and not abs(out[p]) & one:
                        out[p] += one if out[p] > 0 else -one
                skip -= 1


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        jpeg = f.read()
    weights, extra = unpack(direct(jpeg) if "--direct" in sys.argv else through_pixels(jpeg))
    digest = hashlib.sha256(weights).hexdigest()
    print(f"{len(weights) // 4:,} weights, {len(extra):,} bytes of JSON")
    print("SHA-256", digest)
    print("the same as the original" if digest == SHA256 else "NOT the same as the original")
