"""Local-only asset server for Flutter Chrome regression tests."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class AssetHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

    def log_message(self, *_args):
        pass


if __name__ == '__main__':
    assets = Path(__file__).resolve().parents[1] / 'assets'
    handler = partial(AssetHandler, directory=str(assets))
    print('Serving public map test assets at http://localhost:52376', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 52376), handler).serve_forever()
