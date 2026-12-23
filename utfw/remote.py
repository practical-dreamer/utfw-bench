"""Lets the check run commands on the second machine. Started there only while grading.

POST {"user", "command", "unpack": base64 tar, "into": folder} to 127.0.0.1:9444.
"""
import base64
import http.server
import io
import json
import subprocess
import tarfile


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        job = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if job.get("unpack"):
            tarfile.open(fileobj=io.BytesIO(base64.b64decode(job["unpack"]))).extractall(job["into"], filter="tar", numeric_owner=True)
        r = subprocess.run(["setpriv", "--reuid", job["user"], "--regid", job["user"], "--init-groups", "env", "-i", f"HOME=/home/{job['user']}",
                            f"USER={job['user']}", "LANG=C.UTF-8", "bash", "--login", "-c", job["command"]], capture_output=True, text=True, errors="replace")
        body = json.dumps({"code": r.returncode, "out": r.stdout, "err": r.stderr}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


http.server.ThreadingHTTPServer(("127.0.0.1", 9444), Handler).serve_forever()
