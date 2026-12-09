"""Serve _site/ locally the way GitHub Pages does.

    python3 tools/serve.py [port]

/privacy serves privacy.html and /ko serves /ko/index.html, so the
extensionless links on the site work in a local preview too.
"""
import functools
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

SITE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_site")
DEFAULT_PORT = 4173


class PagesRequestHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        file_path = super().translate_path(path)
        if not os.path.exists(file_path) and os.path.isfile(file_path + ".html"):
            return file_path + ".html"
        return file_path


def serve(port):
    handler = functools.partial(PagesRequestHandler, directory=SITE_DIR)
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Serving {SITE_DIR} at http://127.0.0.1:{port}/")
        server.serve_forever()


if __name__ == "__main__":
    serve(int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PORT)
