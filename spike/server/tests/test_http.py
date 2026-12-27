import http.client
import io
import json
from threading import Thread
import unittest
from unittest.mock import patch

from udpipe_spike.analysis import AnalysisError, validate
from udpipe_spike.server import AnalysisHTTPServer


class FakeAnalyzer:
    def __init__(self):
        self.calls = 0

    def analyze(self, source_language, target_language, text, nonce=None):
        validate(source_language, target_language, text, nonce)
        self.calls += 1
        if text == "parser failure canary":
            raise AnalysisError("analysis-unavailable", 503)
        return {"text": text, "sourceLanguage": source_language, "targetLanguage": target_language}


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.analyzer = FakeAnalyzer()
        self.server = AnalysisHTTPServer(("127.0.0.1", 0), self.analyzer)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=2)
        self.log = io.StringIO()

    def tearDown(self):
        self.connection.close()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, path, body):
        encoded = json.dumps(body)
        with patch("sys.stderr", self.log):
            self.connection.request("POST", path, encoded, {"Content-Type": "application/json"})
            response = self.connection.getresponse()
            payload = response.read()
        return response, json.loads(payload)

    def test_analyze_once_and_no_store(self):
        response, body = self.request("/v1/analyze", {"sourceLanguage": "fi", "targetLanguage": "en", "text": "privacy canary"})
        self.assertEqual(response.status, 200)
        self.assertEqual(response.getheader("Cache-Control"), "no-store")
        self.assertEqual(body["text"], "privacy canary")
        self.assertNotIn("privacy canary", self.log.getvalue())

    def test_unsupported_language_does_not_call_parser(self):
        response, body = self.request("/v1/analyze", {"sourceLanguage": "sv", "targetLanguage": "en", "text": "privacy canary"})
        self.assertEqual(response.status, 422)
        self.assertEqual(body, {"error": {"code": "unsupported-source-language"}})
        self.assertEqual(self.analyzer.calls, 0)
        self.assertNotIn("privacy canary", self.log.getvalue())

    def test_parser_error_does_not_echo_input(self):
        response, body = self.request("/v1/analyze", {"sourceLanguage": "fi", "targetLanguage": "en", "text": "parser failure canary"})
        self.assertEqual(response.status, 503)
        self.assertNotIn("parser failure canary", json.dumps(body))
        self.assertNotIn("parser failure canary", self.log.getvalue())

    def test_busy_service_does_not_queue_sentence(self):
        self.server.slots.acquire()
        response, body = self.request("/v1/analyze", {"sourceLanguage": "fi", "targetLanguage": "en", "text": "overload canary"})
        self.server.slots.release()
        self.assertEqual(response.status, 503)
        self.assertEqual(body, {"error": {"code": "analyzer-busy"}})
        self.assertNotIn("overload canary", self.log.getvalue())

    def test_report_rejects_original_context(self):
        response, body = self.request("/v1/reports", {"suggestedFix": "kauppaan", "original": "privacy canary"})
        self.assertEqual(response.status, 400)
        self.assertNotIn("privacy canary", self.log.getvalue())
        response, body = self.request("/v1/reports", {"suggestedFix": "kauppaan"})
        self.assertEqual(response.status, 202)
        self.assertEqual(body["status"], "not-persisted-in-spike")


if __name__ == "__main__":
    unittest.main()
