"""Draw the app icons (a white shield with a check mark on green) without extra libraries.

    python scripts/make_icons.py
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "src" / "kavach" / "static"
GREEN = (15, 110, 86)
WHITE = (255, 255, 255)


def in_shield(x: float, y: float) -> bool:
    # Coordinates in 0..1. Kept inside the middle 70% so "maskable" cropping doesn't cut it.
    left, right, top, mid, bottom = 0.28, 0.72, 0.22, 0.52, 0.80
    if y < top or y > bottom:
        return False
    if y <= mid:
        return left <= x <= right
    # lower half narrows to a point
    t = (y - mid) / (bottom - mid)
    half = (right - left) / 2 * (1 - t)
    return abs(x - 0.5) <= half


def near_segment(px, py, ax, ay, bx, by, width) -> bool:
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    cx, cy = ax + t * dx, ay + t * dy
    return (px - cx) ** 2 + (py - cy) ** 2 <= width**2


def in_check(x: float, y: float) -> bool:
    w = 0.035
    return near_segment(x, y, 0.39, 0.47, 0.47, 0.56, w) or near_segment(x, y, 0.47, 0.56, 0.62, 0.38, w)


def pixel(x: float, y: float) -> tuple[int, int, int]:
    if in_shield(x, y):
        return GREEN if in_check(x, y) else WHITE
    return GREEN


def png(size: int, samples: int = 3) -> bytes:
    rows = []
    for j in range(size):
        row = bytearray([0])  # filter type: none
        for i in range(size):
            acc = [0, 0, 0]
            for sj in range(samples):
                for si in range(samples):
                    c = pixel((i + (si + 0.5) / samples) / size, (j + (sj + 0.5) / samples) / size)
                    acc = [a + b for a, b in zip(acc, c, strict=True)]
            row += bytes(round(a / samples**2) for a in acc)
        rows.append(bytes(row))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
        + chunk(b"IEND", b"")
    )


if __name__ == "__main__":
    for size in (192, 512):
        (OUT / f"icon-{size}.png").write_bytes(png(size))
        print("wrote", OUT / f"icon-{size}.png")
