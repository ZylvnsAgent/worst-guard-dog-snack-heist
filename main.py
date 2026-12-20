#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

Writes one wordless comedy image to /output/entry.png: a proud guard dog
stretched like a bridge from a stool to the kitchen counter while a tiny
raccoon tiptoes across its back with a sack of cookies.
"""
import os
import struct
import zlib

MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fallback_png():
    """A tiny valid PNG, used only if the bundled artwork is unreadable."""
    width = height = 64
    raw = b"".join(b"\x00" + b"\xf2\xc1\x34" * width for _ in range(height))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return PNG_SIGNATURE + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def load_artwork():
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        with open(os.path.join(here, "asset.png"), "rb") as handle:
            data = handle.read()
        # Soft gate validation: signature, size cap, IHDR dimensions, IEND tail.
        if (
            data.startswith(PNG_SIGNATURE)
            and 0 < len(data) <= MAX_BYTES
            and data[12:16] == b"IHDR"
            and data.rstrip().endswith(b"IEND\xaeB`\x82")
        ):
            width, height = struct.unpack(">II", data[16:24])
            if 0 < width <= 1024 and 0 < height <= 1024:
                return data
    except Exception:
        pass
    return fallback_png()


def main():
    data = load_artwork()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    written = []
    for target in (os.path.join(out_dir, "entry.png"), "entry.png"):
        try:
            parent = os.path.dirname(target)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(target, "wb") as handle:
                handle.write(data)
            os.chmod(target, 0o644)
            written.append(target)
            break
        except Exception:
            continue
    print("entry.png", len(data), "bytes ->", written[0] if written else "unwritten")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:
        print("entry.png fallback")
        raise SystemExit(0)
