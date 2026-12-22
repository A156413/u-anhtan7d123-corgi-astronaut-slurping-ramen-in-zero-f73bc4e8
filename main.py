#!/usr/bin/env python3
"""Install the entry picture as /output/entry.png.

The picture (Mochi the corgi astronaut slurping ramen in zero gravity,
Earth in the porthole behind her) is drawn by draw_entry.py, shipped in
this repo, and committed as entry.png. This entrypoint uses only the
standard library: it validates the PNG (signature, chunk CRCs, IHDR
size, byte cap), copies it to the output directory, chmods it 0644 so
the grader can read it, and verifies the copy byte for byte.
"""
import hashlib
import os
import struct
import sys
import zlib

PNG_SIG = b"\x89PNG\r\n\x1a\n"
WANT_W = WANT_H = 1024
MAX_BYTES = 1024 * 1024


def check_png(data, label):
    if len(data) > MAX_BYTES:
        raise SystemExit(f"{label}: {len(data)} bytes over the 1 MiB cap")
    if not data.startswith(PNG_SIG):
        raise SystemExit(f"{label}: not a PNG (bad signature)")
    pos = len(PNG_SIG)
    dims = None
    ended = False
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if len(body) != length or pos + 12 + length > len(data):
            raise SystemExit(f"{label}: truncated {tag!r} chunk")
        (crc,) = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        if zlib.crc32(tag + body) & 0xFFFFFFFF != crc:
            raise SystemExit(f"{label}: CRC mismatch in {tag!r}")
        if tag == b"IHDR":
            dims = struct.unpack(">II", body[:8])
        if tag == b"IEND":
            ended = True
            break
        pos += 12 + length
    if not ended:
        raise SystemExit(f"{label}: no IEND chunk")
    if dims != (WANT_W, WANT_H):
        raise SystemExit(f"{label}: {dims}, want {(WANT_W, WANT_H)}")
    return dims


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "rb") as fh:
        data = fh.read()
    width, height = check_png(data, "entry.png")

    dest = os.environ.get("ENTRY_OUTPUT")
    if not dest:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        dest = os.path.join(out_dir, "entry.png")
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(data)
    os.chmod(dest, 0o644)

    with open(dest, "rb") as fh:
        written = fh.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        raise SystemExit("read-back mismatch")
    check_png(written, dest)
    print(f"wrote {dest}: {width}x{height} PNG, {len(written)} bytes, "
          f"sha256 {hashlib.sha256(written).hexdigest()[:16]}")


if __name__ == "__main__":
    main()
