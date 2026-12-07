import http.server
import json
import os
import socket
import sys
import threading
import urllib.parse
from dataclasses import dataclass
from pathlib import Path

GAME_JS_PATH = "/f6vFl0Es8foI.net/assets/js/BVewp392e4F5.js"
BACKEND_URL = b"https://9p1bb7fwdf.execute-api.us-east-1.amazonaws.com/prod"


@dataclass(frozen=True)
class GameContext:
    root: Path
    assets_dir: Path
    html_file: Path
    game_js_file: Path


def resource_root():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def find_game_html(dl_dir):
    exact = dl_dir / "url=https%3A%2F%2Fclassic.minecraft.net%2F&desktop=true.html"
    if exact.is_file():
        return exact
    candidates = sorted(dl_dir.glob("*.html"))
    if candidates:
        return candidates[0]
    raise FileNotFoundError(f"Game HTML not found in {dl_dir}")


def build_context(root=None):
    root = Path(root) if root is not None else resource_root()
    dl_dir = root / "127.0.0.1_8081" / "dl"
    assets_dir = dl_dir / "assets"
    html_file = find_game_html(dl_dir)
    game_js_file = root / GAME_JS_PATH.lstrip("/")
    if not game_js_file.is_file():
        raise FileNotFoundError(f"Game bundle not found: {game_js_file}")
    if not assets_dir.is_dir():
        raise FileNotFoundError(f"Assets folder not found: {assets_dir}")
    return GameContext(
        root=root,
        assets_dir=assets_dir,
        html_file=html_file,
        game_js_file=game_js_file,
    )


def get_lan_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(0.3)
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except OSError:
            return "127.0.0.1"


class GameHandler(http.server.SimpleHTTPRequestHandler):
    context = None
    directory = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=self.directory, **kwargs)

    def _send(self, data, content_type):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _send_json(self, obj):
        self._send(json.dumps(obj).encode("utf-8"), "application/json")

    def _send_path(self, path, content_type, transform=None):
        data = Path(path).read_bytes()
        if transform is not None:
            data = transform(data)
        self._send(data, content_type)

    def _host_base(self):
        host = self.headers.get("Host")
        if host:
            return f"http://{host}".encode("ascii", "ignore")
        return f"http://127.0.0.1:{self.server.server_address[1]}".encode("ascii")

    def do_GET(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        context = self.context

        if path == "/game/multiplayer-enabled":
            return self._send_json({"multiplayerEnabled": "false"})

        if path == "/game" or path.startswith("/game/"):
            return self._send_json({})

        if path in ("/", "/index.html"):
            return self._send_path(context.html_file, "text/html; charset=utf-8")

        if path == GAME_JS_PATH:
            base = self._host_base()
            return self._send_path(
                context.game_js_file,
                "application/javascript",
                lambda data: data.replace(BACKEND_URL, base),
            )

        if path.startswith("/assets/"):
            rel = path[len("/assets/"):]
            target = (context.assets_dir / rel).resolve()
            assets_root = context.assets_dir.resolve()
            if str(target).startswith(str(assets_root) + os.sep) and target.is_file():
                content_type = self.guess_type(str(target)) or "application/octet-stream"
                return self._send_path(target, content_type)

        return super().do_GET()

    def do_HEAD(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if (
            path in ("/", "/index.html", GAME_JS_PATH)
            or path == "/game"
            or path.startswith("/game/")
            or path.startswith("/assets/")
        ):
            return self.do_GET()
        return super().do_HEAD()

    def do_PUT(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if path == "/game" or path.startswith("/game/"):
            return self._send_json({})
        self.send_error(404)

    def do_POST(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if path == "/game" or path.startswith("/game/"):
            return self._send_json({})
        self.send_error(404)


class GameHTTPServer(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, server_address, context):
        self.context = context
        handler = type(
            "BoundGameHandler",
            (GameHandler,),
            {"context": context, "directory": str(context.root)},
        )
        super().__init__(server_address, handler)


def create_game_server(host, port, context=None):
    context = context if context is not None else build_context()
    return GameHTTPServer((host, port), context)


def serve_in_thread(server):
    thread = threading.Thread(
        target=server.serve_forever,
        kwargs={"poll_interval": 0.2},
        daemon=True,
    )
    thread.start()
    return thread


def stop_game_server(server):
    if server is None:
        return
    server.shutdown()
    server.server_close()
