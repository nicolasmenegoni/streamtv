from __future__ import annotations

import socket
import threading
from collections.abc import Callable

from flask import Flask, Response, render_template_string
from waitress import create_server

from .capture import BOUNDARY, mjpeg_frames
from .settings import Settings

INDEX_HTML = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>StreamTV Local</title>
<style>
html, body { margin: 0; width: 100%; height: 100%; background: #000; overflow: hidden; }
img { width: 100vw; height: 100vh; object-fit: contain; display: block; background: #000; }
.notice {
  position: fixed; left: 16px; bottom: 16px;
  color: #ddd; font: 16px system-ui, sans-serif;
}
</style>
</head>
<body>
<img src="/stream" alt="Tela do PC" decoding="async">
<div class="notice">StreamTV Local</div>
<script>
setTimeout(() => document.querySelector('.notice')?.remove(), 3000);
</script>
</body>
</html>"""


class StreamServer:
    def __init__(self, settings_provider: Callable[[], Settings]):
        self._settings_provider = settings_provider
        self._httpd = None
        self._thread: threading.Thread | None = None
        self.app = Flask(__name__)
        self.app.add_url_rule("/", "index", self._index)
        self.app.add_url_rule("/stream", "stream", self._stream)
        self.app.add_url_rule("/health", "health", self._health)

    def _index(self) -> str:
        return render_template_string(INDEX_HTML)

    def _stream(self) -> Response:
        settings = self._settings_provider().clamp()
        return Response(
            mjpeg_frames(settings),
            mimetype=f"multipart/x-mixed-replace; boundary={BOUNDARY.decode('ascii')}",
            headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
            direct_passthrough=True,
        )

    def _health(self) -> dict[str, str]:
        return {"status": "ok"}

    def start(self) -> None:
        settings = self._settings_provider().clamp()
        self._httpd = create_server(
            self.app,
            host=settings.host,
            port=settings.port,
            threads=8,
            ident="StreamTV Local",
        )
        self._thread = threading.Thread(target=self._httpd.run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.close()
        self._httpd = None
        self._thread = None


def get_lan_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
