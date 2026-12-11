"""Decode one page of Seagull Zebra ZPL ~DG/Z64 print data with Python only."""

import argparse
import base64
import binascii
import re
import struct
import zlib
from pathlib import Path


DOWNLOAD = re.compile(
    rb"~DG([^,\r\n]+),(\d+),(\d+),:Z64:([A-Za-z0-9+/=\r\n]+):([0-9A-Fa-f]{4})"
)
RECALL = re.compile(
    rb"\^FO(-?\d+),(-?\d+)(?:,\d+)?\s*\^XG([^,\^\r\n]+),(\d+),(\d+)\s*\^FS"
)


def decode_graphic(match):
    name, total, stride, payload, checksum = match.groups()
    total, stride = int(total), int(stride)
    if not (0 < stride <= total <= 16_000_000) or total % stride:
        raise ValueError(f"Invalid ~DG dimensions for {name!r}")
    payload = payload.replace(b"\r", b"").replace(b"\n", b"")
    if binascii.crc_hqx(payload, 0) != int(checksum, 16):
        raise ValueError(f"Z64 checksum mismatch for {name!r}; check file integrity")
    decoder = zlib.decompressobj()
    pixels = decoder.decompress(base64.b64decode(payload, validate=True), total + 1)
    if not decoder.eof or decoder.unused_data or len(pixels) != total:
        raise ValueError(f"Decoded size does not match ~DG header for {name!r}")
    return name.upper(), (stride, total // stride, pixels)


def parse_page(data):
    if b"^XA" not in data:
        raise ValueError("Missing ^XA; the PRN does not appear to be ZPL")
    graphics = dict(decode_graphic(match) for match in DOWNLOAD.finditer(data))
    if not graphics:
        raise ValueError("No ~DG graphic using :Z64:; a different graphic decoder is required")
    pages = [RECALL.findall(b) for b in re.findall(rb"\^XA(.*?)\^XZ", data, re.DOTALL) if b"^XG" in b]
    if len(pages) != 1 or not pages[0] or data.count(b"^XG") != len(pages[0]):
        raise ValueError("Expected one graphic page with ^FO x,y followed by ^XG")
    placements = []
    for x, y, name, mx, my in pages[0]:
        if (mx, my) != (b"1", b"1"):
            raise ValueError("Expected 1:1 ^XG magnification")
        if name.upper() not in graphics:
            raise ValueError(f"Missing referenced graphic {name!r}")
        placements.append((int(x), int(y), *graphics[name.upper()]))
    return placements


def paint(placements, width, height):
    width = width or max(x + stride * 8 for x, _, stride, _, _ in placements)
    height = height or max(y + rows for _, y, _, rows, _ in placements)
    if min(width, height) <= 0 or width * height > 50_000_000:
        raise ValueError("Invalid canvas dimensions")
    canvas = [bytearray([255]) * width for _ in range(height)]
    # Zebra uses bit 1 for black, with the leftmost pixel in the highest bit.
    ink_offsets = [tuple(i for i in range(8) if value & (128 >> i)) for value in range(256)]
    for x, y, stride, rows, pixels in placements:
        for row in range(max(0, -y), min(rows, height - y)):
            target = canvas[y + row]
            for idx, value in enumerate(pixels[row * stride:(row + 1) * stride]):
                if value:
                    left = x + idx * 8
                    for offset in ink_offsets[value]:
                        column = left + offset
                        if 0 <= column < width:
                            target[column] = 0
    return canvas


def rotate(canvas, degrees):
    if degrees == 90:
        return [bytes(col) for col in zip(*reversed(canvas))]
    if degrees == 180:
        return [row[::-1] for row in reversed(canvas)]
    if degrees == 270:
        return [bytes(col) for col in reversed(list(zip(*canvas)))]
    return canvas


def png_chunk(kind, payload):
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))


def write_png(path, rows):
    width, height = len(rows[0]), len(rows)
    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    pixels = b"".join(b"\0" + row for row in rows)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(pixels)) + png_chunk(b"IEND", b"")
    )
    return width, height


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=int, help="Roll width in dots before rotation")
    parser.add_argument("--height", type=int, help="Roll length in dots before rotation")
    parser.add_argument("--rotate", type=int, choices=(0, 90, 180, 270), default=0,
                        help="Rotate the PNG clockwise for viewing")
    args = parser.parse_args()
    try:
        page = parse_page(args.input.read_bytes())
        image = rotate(paint(page, args.width, args.height), args.rotate)
        width, height = write_png(args.output, image)
    except (OSError, ValueError, zlib.error) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"{args.output}: {width} x {height} printer dots")


if __name__ == "__main__":
    main()
