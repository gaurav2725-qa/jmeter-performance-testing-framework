"""Start the framework's loopback-only fixture HTTP service."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

if __package__:
    from .safety import load_safety
else:
    from safety import load_safety


class FixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        fixture = load_safety()["fixture"]
        if self.path != fixture["path"]:
            self.send_error(404, "Only the local health fixture is available")
            return
        payload = b'{"status":"ok","service":"jmeter-local-fixture"}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format_string, *args):
        print("fixture: " + format_string % args)


class LoopbackHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    fixture = load_safety()["fixture"]
    server = LoopbackHTTPServer((fixture["host"], fixture["port"]), FixtureHandler)
    print(f"Fixture listening only on http://{fixture['host']}:{fixture['port']}{fixture['path']} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping local fixture.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()