# Copyright 2026 The plumbline harness authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Relay between `agy` and the model gateway that names a thinking level.

`agy` 1.4.10 sends `thinkingBudget: -1` for a model outside its own list. The
Gemini API takes that, but the competition's gateway answers `400` for Gemini 4
Neon, Hydrogen, Carbon and Helium, which accept a thinking level only. `agy`
therefore talks to this relay on 127.0.0.1, which replaces a budget with the
level `serve.py` was given and changes nothing else in the request.

`agy` also makes small side calls to a lighter model. An entry may call only
the model it declares, so the relay answers those `403` itself, as the gateway
would, and they never leave the container. `agy` works on without them.

Calls go on to `GOOGLE_GEMINI_BASE_URL` through the proxy settings in the
environment. Answers are passed back as they stream in, errors with their
status and body. A connection lost on the way is closed on `agy`'s side too,
so that it sees a cut stream and not a complete answer.
"""

import http.client
import http.server
import json
import re
import threading
from typing import Any
import urllib.error
import urllib.request

# seconds without a byte before a call is given up (the egress proxy closes an
# idle connection after 30 minutes)
TIMEOUT = 1860
# headers that describe one connection, or that the forwarded call sets itself
HOP = frozenset({
    "host", "connection", "content-length", "transfer-encoding", "keep-alive",
    "accept-encoding", "te", "trailer", "upgrade", "proxy-authorization",
    "proxy-connection",
})
MODEL_CALL = re.compile(r"/models/([^/:?]+):\w+")


def with_level(body: bytes, level: str) -> bytes:
  """Replaces a thinking budget in a Gemini API request with a level.

  Args:
    body: The request's JSON body.
    level: The thinking level to send, such as `high`.

  Returns:
    The body with `thinkingLevel` in place of `thinkingBudget`, or `body`
    itself when it sets no budget or is not a JSON object.
  """
  try:
    data = json.loads(body)
  except ValueError:
    return body
  config = data.get("generationConfig") if isinstance(data, dict) else None
  thinking = config.get("thinkingConfig") if isinstance(config, dict) else None
  if not isinstance(thinking, dict) or "thinkingBudget" not in thinking:
    return body
  del thinking["thinkingBudget"]
  thinking.setdefault("thinkingLevel", level.upper())
  return json.dumps(data, ensure_ascii=False).encode()


class ModelRelay:
  """HTTP server on 127.0.0.1 that forwards `agy`'s model calls.

  Use as a context manager; `url` is the base URL to give `agy`.
  """

  def __init__(self, upstream: str, model: str, level: str):
    """Prepares the relay.

    Args:
      upstream: Base URL of the model API.
      model: The only model whose calls are forwarded.
      level: Thinking level to send where `agy` sends a budget.
    """
    relay = self
    self.upstream, self.model, self.level = upstream.rstrip("/"), model, level
    self.calls = self.rewritten = self.refused = 0
    self._lock = threading.Lock()

    class Handler(http.server.BaseHTTPRequestHandler):
      protocol_version = "HTTP/1.1"

      def log_message(self, *args: Any) -> None:
        """Keeps request lines out of the harness's log."""

      def do_GET(self) -> None:  # pylint: disable=invalid-name
        relay.forward(self)

      def do_POST(self) -> None:  # pylint: disable=invalid-name
        relay.forward(self)

    self._server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    self._server.daemon_threads = True
    self.url = f"http://127.0.0.1:{self._server.server_address[1]}"

  def __enter__(self) -> "ModelRelay":
    threading.Thread(target=self._server.serve_forever, daemon=True).start()
    return self

  def __exit__(self, *exc: Any) -> None:
    self._server.shutdown()
    self._server.server_close()

  def forward(self, call: http.server.BaseHTTPRequestHandler) -> None:
    """Sends one request on and streams the answer back.

    Args:
      call: The request handler holding `agy`'s request.
    """
    body = read_body(call)
    target = MODEL_CALL.search(call.path)
    if target and target[1] != self.model:
      with self._lock:
        self.refused += 1
      refuse(call, f"{target[1]} is not this entry's model")
      return
    if body and target:
      changed = with_level(body, self.level)
      with self._lock:
        self.calls += 1
        self.rewritten += changed is not body
      body = changed
    request = urllib.request.Request(
        self.upstream + call.path,
        data=body or None,
        headers={k: v for k, v in call.headers.items() if k.lower() not in HOP},
        method=call.command,
    )
    try:
      try:
        answer = urllib.request.urlopen(request, timeout=TIMEOUT)
      except urllib.error.HTTPError as error:
        answer = error  # an HTTP error is an answer: agy handles its status
      with answer:
        call.send_response(answer.status)
        for key, value in answer.headers.items():
          if key.lower() not in HOP and key.lower() not in ("date", "server"):
            call.send_header(key, value)
        call.send_header("Transfer-Encoding", "chunked")
        call.end_headers()
        while piece := answer.read1(65536):
          call.wfile.write(b"%x\r\n%s\r\n" % (len(piece), piece))
          call.wfile.flush()
        call.wfile.write(b"0\r\n\r\n")
    except (OSError, http.client.HTTPException):
      call.close_connection = True


def refuse(call: http.server.BaseHTTPRequestHandler, message: str) -> None:
  """Answers a request with `403` in the Gemini API's error format.

  Args:
    call: The request handler.
    message: Why the call is refused.
  """
  error = {"code": 403, "message": message, "status": "PERMISSION_DENIED"}
  body = json.dumps({"error": error}).encode()
  call.send_response(403)
  call.send_header("Content-Type", "application/json")
  call.send_header("Content-Length", str(len(body)))
  call.end_headers()
  call.wfile.write(body)


def read_body(call: http.server.BaseHTTPRequestHandler) -> bytes:
  """Reads a request body sent with a length or in chunks.

  Args:
    call: The request handler.

  Returns:
    The body's bytes.
  """
  if "chunked" not in (call.headers.get("Transfer-Encoding") or "").lower():
    return call.rfile.read(int(call.headers.get("Content-Length") or 0))
  out = b""
  while size := int(call.rfile.readline().split(b";")[0], 16):
    out += call.rfile.read(size)
    call.rfile.readline()
  while call.rfile.readline().strip():
    pass  # trailers
  return out
