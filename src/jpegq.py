"""JPEG quantization tables, encoding with custom tables, and the compression rate."""
import io

import numpy as np
from PIL import Image

# IJG / JPEG Annex K tables in natural (row-major) order.
STD_LUMA = [
    16, 11, 10, 16, 24, 40, 51, 61,
    12, 12, 14, 19, 26, 58, 60, 55,
    14, 13, 16, 24, 40, 57, 69, 56,
    14, 17, 22, 29, 51, 87, 80, 62,
    18, 22, 37, 56, 68, 109, 103, 77,
    24, 35, 55, 64, 81, 104, 113, 92,
    49, 64, 78, 87, 103, 121, 120, 101,
    72, 92, 95, 98, 112, 100, 103, 99,
]
STD_CHROMA = [
    17, 18, 24, 47, 99, 99, 99, 99,
    18, 21, 26, 66, 99, 99, 99, 99,
    24, 26, 56, 99, 99, 99, 99, 99,
    47, 66, 99, 99, 99, 99, 99, 99,
    99, 99, 99, 99, 99, 99, 99, 99,
    99, 99, 99, 99, 99, 99, 99, 99,
    99, 99, 99, 99, 99, 99, 99, 99,
    99, 99, 99, 99, 99, 99, 99, 99,
]


def _zigzag_positions():
    order = sorted(((r, c) for r in range(8) for c in range(8)),
                   key=lambda rc: (rc[0] + rc[1], rc[0] if (rc[0] + rc[1]) % 2 else rc[1]))
    return [r * 8 + c for r, c in order]


ZIGZAG = _zigzag_positions()


def from_zigzag(values):
    """64 values in zig-zag order -> 64 values in natural order."""
    out = [0] * 64
    for k, pos in enumerate(ZIGZAG):
        out[pos] = int(values[k])
    return out


def to_zigzag(table):
    return [int(table[pos]) for pos in ZIGZAG]


def ijg_scale(table, quality):
    """libjpeg jpeg_quality_scaling plus jpeg_add_quant_table with force_baseline."""
    quality = min(max(int(quality), 1), 100)
    scale = 5000 // quality if quality < 50 else 200 - 2 * quality
    return [min(max((t * scale + 50) // 100, 1), 255) for t in table]


def sorted_random(rng, s, e):
    """Paper Sec. 4.1: 64 integers in [s, e], sorted ascending, laid out in zig-zag order."""
    vals = np.sort(rng.integers(s, e + 1, size=64))
    return from_zigzag(vals)


def uniform_random(rng, s, e):
    """Same marginal values as sorted_random, no ordering."""
    return [int(v) for v in rng.integers(s, e + 1, size=64)]


def ramp(s, e):
    """Deterministic table: expected order statistics of 64 uniform draws on [s, e], in zig-zag order."""
    vals = [int(round(s + (e - s) * (k + 1) / 65.0)) for k in range(64)]
    return from_zigzag(vals)


def encode(img, table=None, quality=None, chroma_table=None):
    """JPEG bytes for an RGB PIL image, 4:2:0 subsampling, standard Huffman tables.

    table given: that table for luma and, unless chroma_table is given, for chroma too.
    quality given: the standard IJG luma and chroma tables scaled to that quality.
    """
    buf = io.BytesIO()
    if table is not None:
        tables = [list(table)] + ([list(chroma_table)] if chroma_table is not None else [])
        img.save(buf, format="JPEG", qtables=tables, subsampling=2)
    else:
        img.save(buf, format="JPEG", quality=int(quality), subsampling=2)
    return buf.getvalue()


def compression_rate(img, jpeg_bytes):
    """Raw 24-bit bitmap size over JPEG size (paper Sec. 3.2)."""
    w, h = img.size
    return (w * h * 3) / len(jpeg_bytes)


def decode(jpeg_bytes):
    return Image.open(io.BytesIO(jpeg_bytes)).convert("RGB")


def read_dqt(jpeg_bytes):
    """Quantization tables stored in the file, returned in natural order (DQT stores zig-zag)."""
    tables, i, data = {}, 2, jpeg_bytes
    while i < len(data) - 4:
        if data[i] != 0xFF:
            break
        marker, seg_len = data[i + 1], int.from_bytes(data[i + 2:i + 4], "big")
        if marker == 0xDB:
            j, end = i + 4, i + 2 + seg_len
            while j < end:
                pq, tq = data[j] >> 4, data[j] & 15
                n = 128 if pq else 64
                raw = data[j + 1:j + 1 + n]
                vals = [int.from_bytes(raw[k:k + 2], "big") for k in range(0, 128, 2)] if pq else list(raw)
                tables[tq] = from_zigzag(vals)
                j += 1 + n
        if marker == 0xDA:
            break
        i += 2 + seg_len
    return tables
