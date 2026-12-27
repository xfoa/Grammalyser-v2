import argparse
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


def request(port, text, source="fi", target="en"):
    connection = HTTPConnection("127.0.0.1", port, timeout=10)
    body = json.dumps({"sourceLanguage": source, "targetLanguage": target, "text": text})
    try:
        connection.request("POST", "/v1/analyze", body, {"Content-Type": "application/json"})
        response = connection.getresponse()
        payload = response.read()
        return response.status, payload
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--python", required=True)
    parser.add_argument("--port", type=int, default=8790)
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args()
    canaries = [f"ZqPrivacyCanary{index}Xq salaisuus{index}" for index in range(32)]
    environment = dict(os.environ)
    environment["UDPIPE_MODEL_PATH"] = str(Path(arguments.model).resolve())
    environment["PYTHONPATH"] = str(Path(__file__).parents[1].resolve())
    python = str(Path(arguments.python).absolute())
    with tempfile.TemporaryDirectory(dir=Path(arguments.model).parents[1]) as directory:
        work = Path(directory)
        before = set(work.iterdir())
        process = subprocess.Popen([python, "-m", "udpipe_spike.server", "--port", str(arguments.port)], cwd=work, env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        responses = []
        try:
            deadline = time.monotonic() + 15
            connection = None
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    stdout, stderr = process.communicate()
                    raise RuntimeError(f"service-exited-{process.returncode}: {stdout} {stderr}")
                try:
                    if connection is None:
                        connection = HTTPConnection("127.0.0.1", arguments.port, timeout=1)
                    connection.request("GET", "/health")
                    response = connection.getresponse()
                    response.read()
                    if response.status == 200:
                        connection.close()
                        break
                except OSError:
                    if connection is not None:
                        connection.close()
                    connection = None
                    time.sleep(0.01)
            else:
                raise RuntimeError("service-not-ready")
            with ThreadPoolExecutor(max_workers=8) as executor:
                responses.extend(executor.map(lambda text: request(arguments.port, text), canaries))
            responses.append(request(arguments.port, canaries[0], source="sv"))
            responses.append(request(arguments.port, canaries[1] + "\n" + canaries[2]))
            responses.append(request(arguments.port, canaries[3] * 30))
            responses.append(request(arguments.port, ""))
        finally:
            process.terminate()
            stdout, stderr = process.communicate(timeout=5)
        after = set(work.iterdir())
        new_files = [path for path in after - before if path.is_file()]
        file_contents = b"".join(path.read_bytes() for path in new_files)
        leaked = []
        for index, canary in enumerate(canaries):
            encoded = canary.encode()
            sources = []
            if canary in stdout:
                sources.append("stdout")
            if canary in stderr:
                sources.append("stderr")
            if encoded in file_contents:
                sources.append("temporary-files")
            for status, payload in responses:
                if encoded in payload and status != 200:
                    sources.append(f"error-response-{status}")
            if sources:
                leaked.append({"canary": index, "sources": sources})
        result = {"requestCount": len(responses), "concurrency": 8, "statusCounts": {str(status): sum(item[0] == status for item in responses) for status in sorted({item[0] for item in responses})}, "stdoutBytes": len(stdout.encode()), "stderrBytes": len(stderr.encode()), "newFileCount": len(new_files), "leakedCanaries": leaked, "scope": "Application process output, error responses, and request-local working directory. Does not cover host swap, crash dumps, proxies, or external telemetry."}
        Path(arguments.output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        if leaked or stderr or new_files:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
