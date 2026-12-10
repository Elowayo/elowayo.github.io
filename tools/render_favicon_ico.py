"""Render assets/img/favicon.svg into assets/img/favicon.ico (16 and 32 px).

    python3 tools/render_favicon_ico.py

Browsers that cannot use the SVG favicon fall back to the ICO. Needs Google
Chrome (or CHROME) to draw the SVG and macOS sips to scale it down.
"""
import os
import struct
import subprocess
import sys
import tempfile

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS_DIR)
from render_og_images import ROOT, find_chrome  # noqa: E402

SOURCE_SVG = os.path.join(ROOT, "assets", "img", "favicon.svg")
OUTPUT_ICO = os.path.join(ROOT, "assets", "img", "favicon.ico")
ICON_SIZES = [16, 32]
MASTER_SIZE = 512
ICO_HEADER = struct.Struct("<HHH")
ICO_ENTRY = struct.Struct("<BBBBHHII")
ICO_TYPE_ICON = 1
BITS_PER_PIXEL = 32


def render_master_png(chrome, work_dir):
    master_path = os.path.join(work_dir, "master.png")
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--default-background-color=00000000",
            f"--user-data-dir={os.path.join(work_dir, 'profile')}",
            f"--window-size={MASTER_SIZE},{MASTER_SIZE}",
            f"--screenshot={master_path}",
            f"file://{SOURCE_SVG}",
        ],
        check=True,
        capture_output=True,
    )
    return master_path


def scale_png(master_path, size, work_dir):
    scaled_path = os.path.join(work_dir, f"icon-{size}.png")
    subprocess.run(
        ["sips", "-z", str(size), str(size), master_path, "--out", scaled_path],
        check=True,
        capture_output=True,
    )
    with open(scaled_path, "rb") as png_file:
        return png_file.read()


def pack_ico(pngs_by_size):
    header = ICO_HEADER.pack(0, ICO_TYPE_ICON, len(pngs_by_size))
    offset = ICO_HEADER.size + ICO_ENTRY.size * len(pngs_by_size)
    entries, images = b"", b""
    for size, png in pngs_by_size.items():
        entries += ICO_ENTRY.pack(size, size, 0, 0, 1, BITS_PER_PIXEL, len(png), offset)
        images += png
        offset += len(png)
    return header + entries + images


def main():
    chrome = find_chrome()
    with tempfile.TemporaryDirectory() as work_dir:
        master_path = render_master_png(chrome, work_dir)
        pngs_by_size = {size: scale_png(master_path, size, work_dir) for size in ICON_SIZES}
    with open(OUTPUT_ICO, "wb") as ico_file:
        ico_file.write(pack_ico(pngs_by_size))
    print("wrote", os.path.relpath(OUTPUT_ICO, ROOT))


if __name__ == "__main__":
    main()
