import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from threading import BoundedSemaphore

from .analysis import AnalysisError, Analyzer
from .engine import EngineError, UDPipeEngine


MAX_BODY = 4096
ALLOWED_REQUEST_FIELDS = {"sourceLanguage", "targetLanguage", "text", "nonce"}


def error_body(code):
    return {"error": {"code": code}}


class AnalysisHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, analyzer):
        super().__init__(address, AnalysisHandler)
        self.analyzer = analyzer
        self.slots = BoundedSemaphore(1)


class AnalysisHandler(BaseHTTPRequestHandler):
    server_version = "GrammalyserSpike"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        pass

    def send_json(self, status, body):
        payload = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {"status": "ready", "engine": "udpipe-1"})
        else:
            self.send_json(404, error_body("not-found"))

    def do_POST(self):
        if self.path == "/v1/reports":
            self.handle_report()
            return
        if self.path != "/v1/analyze":
            self.send_json(404, error_body("not-found"))
            return
        body = self.read_json()
        if body is None:
            return
        if set(body) - ALLOWED_REQUEST_FIELDS:
            self.send_json(400, error_body("unknown-request-field"))
            return
        if not self.server.slots.acquire(blocking=False):
            self.send_json(503, error_body("analyzer-busy"))
            return
        try:
            result = self.server.analyzer.analyze(
                body.get("sourceLanguage"),
                body.get("targetLanguage"),
                body.get("text"),
                body.get("nonce"),
            )
        except AnalysisError as error:
            self.send_json(error.status, error_body(error.code))
        except Exception:
            self.send_json(503, error_body("analysis-unavailable"))
        else:
            self.send_json(200, result)
        finally:
            self.server.slots.release()

    def handle_report(self):
        body = self.read_json()
        if body is None:
            return
        if set(body) != {"suggestedFix"} or not isinstance(body["suggestedFix"], str):
            self.send_json(400, error_body("invalid-report"))
            return
        if not body["suggestedFix"].strip() or len(body["suggestedFix"]) > 500:
            self.send_json(422, error_body("invalid-suggested-fix"))
            return
        self.send_json(202, {"status": "not-persisted-in-spike"})

    def read_json(self):
        if self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
            self.send_json(415, error_body("unsupported-media-type"))
            return None
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self.send_json(400, error_body("invalid-content-length"))
            return None
        if length < 0 or length > MAX_BODY:
            self.send_json(413, error_body("request-body-too-large"))
            return None
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw)
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(400, error_body("invalid-json"))
            return None
        if not isinstance(body, dict):
            self.send_json(400, error_body("invalid-request"))
            return None
        return body


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8080, type=int)
    arguments = parser.parse_args()
    model_path = os.environ.get("UDPIPE_MODEL_PATH")
    if not model_path:
        raise SystemExit("Set UDPIPE_MODEL_PATH to the Finnish UDPipe 1 model.")
    try:
        engine = UDPipeEngine(model_path)
    except EngineError:
        raise SystemExit("The UDPipe 1 binding or model could not be loaded.") from None
    server = AnalysisHTTPServer((arguments.host, arguments.port), Analyzer(engine))
    print("UDPipe 1 spike ready on the configured local address.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
