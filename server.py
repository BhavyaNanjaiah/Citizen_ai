#!/usr/bin/env python3
"""Production-style local server for Aarogya AI Module 1."""

from __future__ import annotations

import json
import mimetypes
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_ROOT = APP_ROOT / "frontend"
DATA_ROOT = APP_ROOT / "data"
LOG_ROOT = APP_ROOT / "logs"
LOG_FILE = LOG_ROOT / "interactions.jsonl"

HOST = os.getenv("AAROGYA_HOST", "127.0.0.1")
PORT = int(os.getenv("AAROGYA_PORT", "8001"))
SARVAM_BASE_URL = os.getenv("SARVAM_BASE_URL", "https://api.sarvam.ai")
SERVER_SARVAM_KEY = os.getenv("SARVAM_API_KEY", "")

ALLOWED_SARVAM_ENDPOINTS = {
    "/translate",
    "/speech-to-text",
    "/text-to-speech",
    "/v1/chat/completions",
}


class AarogyaHandler(BaseHTTPRequestHandler):
    server_version = "AarogyaModule1/1.0"

    def do_GET(self) -> None:
        route = urllib.parse.urlparse(self.path).path
        if route == "/api/health":
            self.write_json(
                200,
                {
                    "status": "ok",
                    "module": "module_1",
                    "sarvam_key_configured": bool(SERVER_SARVAM_KEY),
                },
            )
            return
        if route == "/api/facilities":
            self.serve_file(DATA_ROOT / "facilities.json")
            return
        if route == "/":
            self.serve_file(FRONTEND_ROOT / "index.html")
            return

        requested = (FRONTEND_ROOT / route.lstrip("/")).resolve()
        if requested.is_file() and FRONTEND_ROOT in requested.parents:
            self.serve_file(requested)
            return
        self.write_json(404, {"error": "Route not found"})

    def do_POST(self) -> None:
        route = urllib.parse.urlparse(self.path).path
        if route == "/api/log":
            self.log_interaction()
            return
        if route.startswith("/api/sarvam/"):
            self.proxy_sarvam(route.removeprefix("/api/sarvam"))
            return
        self.write_json(404, {"error": "Route not found"})

    def serve_file(self, path: Path) -> None:
        if not path.exists():
            self.write_json(404, {"error": "File not found"})
            return

        body = path.read_bytes()
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send_response(200)
        self.add_common_headers()
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_interaction(self) -> None:
        payload = self.read_json_body()
        if payload is None:
            self.write_json(400, {"error": "Invalid JSON body"})
            return

        LOG_ROOT.mkdir(parents=True, exist_ok=True)
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "session_id": payload.get("session_id", ""),
            "user_type": payload.get("user_type", "citizen"),
            "module_used": payload.get("module_used", "module_1"),
            "detected_language": payload.get("detected_language", "english"),
            "location": payload.get("location", ""),
            "user_input": payload.get("user_input", ""),
            "response": payload.get("response", ""),
        }
        with LOG_FILE.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        self.write_json(201, {"status": "logged"})

    def proxy_sarvam(self, target_path: str) -> None:
        if target_path not in ALLOWED_SARVAM_ENDPOINTS:
            self.write_json(403, {"error": "Sarvam endpoint not allowed"})
            return

        api_key = SERVER_SARVAM_KEY or self.headers.get("api-subscription-key", "")
        if not api_key:
            self.write_json(400, {"error": "Missing Sarvam API subscription key"})
            return

        body_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(body_length)
        headers = {"api-subscription-key": api_key}
        content_type = self.headers.get("Content-Type")
        if content_type:
            headers["Content-Type"] = content_type

        request = urllib.request.Request(
            f"{SARVAM_BASE_URL}{target_path}",
            data=body,
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                response_body = response.read()
                self.send_response(response.status)
                self.add_common_headers()
                self.send_header("Content-Type", response.headers.get("Content-Type", "application/json"))
                self.send_header("Content-Length", str(len(response_body)))
                self.end_headers()
                self.wfile.write(response_body)
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            self.write_json(error.code, {"error": detail or error.reason})
        except urllib.error.URLError as error:
            self.write_json(502, {"error": str(error.reason)})

    def read_json_body(self) -> dict | None:
        try:
            body_length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(body_length)
            return json.loads(body.decode("utf-8") or "{}")
        except (ValueError, json.JSONDecodeError):
            return None

    def write_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.add_common_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def add_common_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")


def main() -> None:
    LOG_ROOT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((HOST, PORT), AarogyaHandler)
    print(f"Aarogya AI Module 1 running at http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
