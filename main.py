"""Lumen Studio Pro — Python Desktop Host (PyWebView + Local HTTP Server).

Serves the exact Lumen Studio Pro UI without modifying any visual design
and runs it as a native desktop window (with automatic Edge/browser fallback
if pywebview is not installed yet).
"""

from __future__ import annotations

import functools
import http.server
import importlib
import os
import socketserver
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

try:
    rembg = importlib.import_module("rembg")
    new_session = rembg.new_session
    remove = rembg.remove
except ImportError as exc:
    new_session = None
    remove = None
    REMBG_IMPORT_ERROR = exc
else:
    REMBG_IMPORT_ERROR = None


MAX_BACKGROUND_REMOVAL_BYTES = 24 * 1024 * 1024
BACKGROUND_REMOVAL_MODELS = {"isnet-general-use", "u2net_human_seg"}
_background_removal_sessions = {}
_background_removal_lock = threading.Lock()


def get_resource_dir() -> Path:
    """Resolve the ui/ directory both in normal Python and PyInstaller .exe."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)  # type: ignore[attr-defined]
    else:
        base = Path(__file__).resolve().parent
    return base / "ui"


class QuietHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        pass

    def _send_text(self, status: int, message: str) -> None:
        body = message.encode("utf-8")
        self.close_connection = True
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        request_url = urlsplit(self.path)
        if request_url.path != "/api/remove-background":
            self._send_text(404, "Unknown local API endpoint.")
            return

        query = parse_qs(request_url.query, keep_blank_values=True)
        model_name = query.get("model", ["isnet-general-use"])[0]
        if model_name not in BACKGROUND_REMOVAL_MODELS:
            self._send_text(400, "Choose a supported local AI model.")
            return
        matting_value = query.get("matting", ["true"])[0].lower()
        if matting_value not in {"true", "false"}:
            self._send_text(400, "The edge-refinement setting must be true or false.")
            return
        alpha_matting = matting_value == "true"

        content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
        if content_type != "image/png":
            self._send_text(415, "Send the image as image/png.")
            return

        try:
            content_length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self._send_text(400, "A valid Content-Length header is required.")
            return

        if content_length <= 0:
            self._send_text(400, "The image is empty.")
            return
        if content_length > MAX_BACKGROUND_REMOVAL_BYTES:
            self._send_text(413, "The image is too large for local background removal.")
            return

        image_bytes = self.rfile.read(content_length)
        if len(image_bytes) != content_length:
            self._send_text(400, "The image upload was incomplete.")
            return

        try:
            if REMBG_IMPORT_ERROR is not None or new_session is None or remove is None:
                self._send_text(
                    503,
                    "Local AI background removal is unavailable: "
                    "the 'rembg[cpu]' package is not installed in the "
                    "Python interpreter running Lumen Studio Pro.",
                )
                return
            with _background_removal_lock:
                session = _background_removal_sessions.get(model_name)
                if session is None:
                    session = new_session(model_name)
                    _background_removal_sessions[model_name] = session
                result = remove(
                    image_bytes,
                    session=session,
                    alpha_matting=alpha_matting,
                    force_return_bytes=True,
                )
        except Exception as exc:
            self._send_text(
                500,
                f"Local AI background removal failed ({type(exc).__name__}): {exc}",
            )
            return

        if not isinstance(result, bytes):
            self._send_text(500, "The local AI model returned an invalid image.")
            return

        self.send_response(200)
        self.send_header("Content-Type", "image/png")
        self.send_header("Content-Length", str(len(result)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(result)


def start_local_server(ui_dir: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHTTPRequestHandler, directory=str(ui_dir))
    server = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def launch_edge_app_fallback(url: str) -> bool:
    """Fallback to Microsoft Edge app mode on Windows if pywebview is absent."""
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for exe in candidates:
        if os.path.exists(exe):
            subprocess.Popen([exe, f"--app={url}", "--window-size=1440,900"])
            return True
    return False


def main() -> None:
    ui_dir = get_resource_dir()
    if not (ui_dir / "index.html").exists():
        raise FileNotFoundError(f"Could not find UI entry file at {ui_dir / 'index.html'}")

    server, port = start_local_server(ui_dir)
    url = f"http://127.0.0.1:{port}/index.html"

    try:
        import webview  # type: ignore

        webview.create_window(
            "Lumen Studio Pro",
            url,
            width=1440,
            height=900,
            min_size=(1024, 680),
            background_color="#0d0e11",
        )
        webview.start()
    except ImportError:
        if not launch_edge_app_fallback(url):
            webbrowser.open(url)
        print(f"Lumen Studio Pro running at {url} (Press Ctrl+C to quit)")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
