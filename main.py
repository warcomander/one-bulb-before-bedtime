"""One Bulb Before Bedtime — one square image entry.

Writes the bundled 1024x1024 JPEG to /output/entry.png.
A sleepy penguin keeper balances on fish crates, screwing a giant
glowing bulb into a tiny lighthouse for yawning boats.
"""

import shutil
from pathlib import Path

SOURCE = Path(__file__).with_name("one-bulb-before-bedtime.jpg")
DESTINATION = Path("/output/entry.png")


def jpeg_dimensions(blob: bytes) -> tuple[int, int]:
    """Walk JPEG markers until a start-of-frame segment reports its size."""
    if blob[:2] != b"\xff\xd8":
        raise ValueError("missing JPEG start-of-image marker")
    cursor = 2
    frame_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                     0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while cursor + 4 <= len(blob):
        if blob[cursor] != 0xFF:
            raise ValueError(f"expected marker at byte {cursor}")
        marker = blob[cursor + 1]
        if marker in frame_markers:
            height = int.from_bytes(blob[cursor + 5:cursor + 7], "big")
            width = int.from_bytes(blob[cursor + 7:cursor + 9], "big")
            return width, height
        if marker == 0xDA:
            break
        segment = int.from_bytes(blob[cursor + 2:cursor + 4], "big")
        if segment < 2:
            raise ValueError(f"bad segment length {segment}")
        cursor += 2 + segment
    raise ValueError("no start-of-frame segment found")


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(f"bundled image missing: {SOURCE}")
    payload = SOURCE.read_bytes()
    if payload[:3] != b"\xff\xd8\xff":
        raise ValueError(f"bundled image is not a JPEG: {payload[:3]!r}")
    width, height = jpeg_dimensions(payload)
    if (width, height) != (1024, 1024):
        raise ValueError(f"expected a square 1024 image, got {width}x{height}")
    if payload[-2:] != b"\xff\xd9":
        raise ValueError("bundled image lacks its end-of-image marker")
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, DESTINATION)
    written = DESTINATION.stat().st_size
    if written != SOURCE.stat().st_size:
        raise IOError(f"short write: {written} bytes")
    print(f"wrote {DESTINATION} ({written} bytes)")


if __name__ == "__main__":
    main()
