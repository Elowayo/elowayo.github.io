"""Render the Open Graph images from design/og/og-images.html into assets/img/og/.

    python3 tools/render_og_images.py

Each image is a section of that page, shown on its own by its #id, and saved
as og-<id>.png at 1200x630. Needs Google Chrome; set CHROME to use another
Chromium-based browser.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_PAGE = os.path.join(ROOT, "design", "og", "og-images.html")
OUTPUT_DIR = os.path.join(ROOT, "assets", "img", "og")
IMAGE_IDS = ["home-en", "home-ko", "patients-en", "patients-ko", "default"]
IMAGE_WIDTH = 1200
IMAGE_HEIGHT = 630
FONT_LOAD_BUDGET_MS = 5000
DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def find_chrome():
    chrome = os.environ.get("CHROME", DEFAULT_CHROME)
    if not os.path.exists(chrome):
        sys.exit(f"Chrome not found at {chrome}; set CHROME to its path")
    return chrome


def render_image(chrome, image_id, profile_dir):
    output_path = os.path.join(OUTPUT_DIR, f"og-{image_id}.png")
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--user-data-dir={profile_dir}",
            f"--window-size={IMAGE_WIDTH},{IMAGE_HEIGHT}",
            f"--virtual-time-budget={FONT_LOAD_BUDGET_MS}",
            f"--screenshot={output_path}",
            f"file://{SOURCE_PAGE}#{image_id}",
        ],
        check=True,
        capture_output=True,
    )
    return output_path


def main():
    chrome = find_chrome()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with tempfile.TemporaryDirectory() as profile_dir:
        for image_id in IMAGE_IDS:
            print("wrote", os.path.relpath(render_image(chrome, image_id, profile_dir), ROOT))


if __name__ == "__main__":
    main()
