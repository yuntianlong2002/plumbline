# Copyright 2026 Google LLC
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
#
# Modifications copyright 2026 The plumbline harness authors: an engineering
# system prompt, rounds for unwritten outputs, review (optional) and verification
# after agy's answer, and an account mode for local development.

"""plumbline: an engineering harness around the Antigravity CLI (`agy`).

Built on the kit's agy-gemini sample. agy does the agent loop; plumbline adds an
engineer's working method to the system prompt (a written checklist of the
contract, facts from the documents, calculations in code, and an independent
constraint check, /tmp/work/verify.py), and after agy's answer a short round for
any named output not written yet, an optional review round, and a verification
gate (the harness runs that check on the deliverables and hands the failures
back). task_mcp.py adds the time left, reminders of unwritten outputs and a
scope guard to the tools.

The sample's description follows.

Antigravity CLI (`agy`) harness that runs one headless session per task.

`agy` runs in the serve container with its built-in local tools disabled
(`tools: []`). Instead, the model interacts with the task container through MCP:
`task_mcp.py` exposes container tools (`shell`, `read_file`, `write_file`,
`edit_file`) over `taskbridge.Relay`, and the task's own MCP servers are
proxied through the same relay. All tools are loaded eagerly so the model sees
every schema up front.

Runs that lose their connection before answering, hit a rate limit, or produce
no output for `STALL_SEC` seconds are automatically resumed in the same
conversation (up to `MAX_RUNS` total runs).
"""

from __future__ import annotations

import asyncio
import collections
import contextlib
import json
import os
import pathlib
import posixpath
import re
import shlex
import signal
import sys
import tempfile
import time
from typing import Any

import harness
import taskbridge

HERE = pathlib.Path(__file__).resolve().parent
AGY = os.environ.get("AGY_BIN") or "/opt/harness/bin/agy"
# Local runs only: AGY_ACCOUNT=1 uses the agy sign-in of the user whose home is
# AGY_REAL_HOME (their plan's quota) instead of a Gemini API key. Credits stay off.
ACCOUNT = os.environ.get("AGY_ACCOUNT") == "1"
TOKEN = ".gemini/antigravity-cli/antigravity-oauth-token"
EFFORT = os.environ.get("AGY_EFFORT", "high")
# After agy's answer: a short round for named outputs not written yet, optional
# review rounds (the model re-checks its work against every requirement; off by
# default: on the first dev tasks they never changed an outcome but cost tokens),
# then verification rounds (the harness runs the model's own constraint check,
# /tmp/work/verify.py, on the deliverables and hands back any failures).
REVIEW_ROUNDS = int(os.environ.get("REVIEW_ROUNDS", "0"))
REVIEW_MIN_SEC = 600  # time left that a review round needs
DELIVER_MIN_SEC = 300  # time left that the missing-outputs round needs
VERIFY_ROUNDS = int(os.environ.get("VERIFY_ROUNDS", "1"))
VERIFY_SCRIPT = "/tmp/work/verify.py"
VERIFY_TIMEOUT = 180  # seconds verify.py may run
VERIFY_MIN_SEC = 300  # time left that a fixing round needs
NO_VERIFY = "PLUMBLINE_NO_VERIFY_SCRIPT"
# touched in the task container at the start: a named output older than this
# is still the file the task started with
START_MARK = "/tmp/.plumbline_start"
# absolute paths named in a task statement
PATH_RE = re.compile(r"(?<![\w.~-])(/(?:[\w.@+-]+/)*[\w.@+-]+/?)")
PATH_ROOTS = (
    "/app/",
    "/filesystem/",
    "/workspace/",
    "/home/",
    "/data/",
    "/output",
    "/mnt/",
    "/srv/",
    "/project",
)
# relative paths a task statement names (`output/x.py`), from the workdir
REL_PATH_RE = re.compile(
    r"(?<![\w.~/:@-])((?:[\w@+-][\w.@+-]*/)+[\w@+-][\w.@+-]*"
    r"\.[A-Za-z][A-Za-z0-9]{0,5})(?![\w/])"
)
OUTPUT_DIRS = frozenset({
    "output", "outputs", "out", "submission", "submissions", "deliverable",
    "deliverables", "result", "results", "report", "reports", "answer",
    "answers", "export", "exports",
})
FAIL_RE = re.compile(r"\bFAIL")
# summary lines that count no failures: "5 PASS, 0 FAIL", "FAILED: 0", "no FAIL"
NO_FAILS_RE = re.compile(
    r"\b(?:0|no|zero)\s+FAIL|\bFAIL(?:S|ED|URES?)?\s*[:=]\s*0(?!\.?\d)", re.I
)
REVIEW_PROMPT = """Before you finish, review your work as an independent checker would.
1. Re-read the task statement (repeated below) and your checklist (/tmp/work/checklist.md). List every explicit \
requirement: each deliverable (path, name, format, required contents), each value or decision asked for, each \
constraint.
2. For each requirement, open the actual file again with your tools and confirm it is there and correct. Do not \
rely on memory of what you wrote.
3. Re-check the key numbers: recompute them with code, check units and consistency between files.
4. Hard constraints decide most of the credit: one violation caps a deliverable at a fraction of its score, however \
good the rest. Write {verify}: it reads the deliverables from disk (not your variables or memory), checks every hard \
constraint the task and its project criteria state (capacity against demand, clearances, clashes, connectivity, \
limits, required counts and formats), and prints one line per constraint: PASS or FAIL, the computed value, the limit \
and the margin. Run it and fix every FAIL in the deliverable itself until all pass; then improve any objective the \
task asks you to optimize, running it again after each change.
5. Fix everything else that is missing or wrong now.
{paths}
When the work is complete, answer without calling a tool with your final summary.

The task statement:
{instruction}"""
DELIVER_PROMPT = """These outputs the task names are not written yet (ignore one that is optional or not an \
output):
{paths}
Write each one now at exactly that path, name and format, check it against the task statement, then answer with \
your final summary."""
VERIFY_PROMPT = """Your {verify}, run on the deliverables as they are now, still reports failures:
{fails}
A deliverable that violates a hard constraint is capped at a fraction of its credit, however good the rest. Fix each \
failure in the deliverable itself (or fix the check if it is wrong, and say why), run the script again until it \
passes, then answer with your final summary."""
STOP_BEFORE_SEC = 90
# agy is stopped and resumed after this long without output (longer than one
# command may run, 600 s)
STALL_SEC = 2400
WATCH_SEC = 30
# SIGKILL follows SIGTERM after this long
KILL_GRACE_SEC = 10
MAX_RUNS = 4
# a rate-limited run is resumed after this long times its number
BACKOFF_SEC = 60
# bytes; Linux refuses one argument over 128 KiB (MAX_ARG_STRLEN)
MAX_ARGV_PROMPT = 100_000
TASK_TOOLS = ("shell", "read_file", "write_file", "edit_file")
# Models built into agy 1.4.10 for a Gemini API key (`agy models`); agy applies
# its own compaction limit to each. (agy 1.6.1 also builds in gemini-4-neon at a
# set effort, but its TLS ClientHello carries Encrypted Client Hello, which the
# kit's egress proxy refuses; the entry stays on the sample's 1.4.10, where
# gemini-4-neon runs as a custom model.)
CATALOG = (
    "gemini-4-argon",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.1-pro",
)
# Any other model runs as a custom model, which agy compacts only if
# settings.json gives it a token budget, once its token estimate passes the
# budget minus its output reserve (about 70k tokens, measured on agy 1.3.3
# and 1.4.10)
CUSTOM_SUFFIX = "-byom"
AGY_RESERVE = 70_000
# tokens; Gemini's context window (set AGY_CONTEXT_WINDOW for another)
CONTEXT_WINDOW = int(os.environ.get("AGY_CONTEXT_WINDOW") or 1_048_576)
RESUME = (
    "Your previous run was interrupted. Continue the task where you left off."
)
# How agy (a Go binary) reports a connection it lost or could not make, and the
# gateway's 500 for a stream its upstream ended early
TRANSPORT = re.compile(
    r"error sending request|unexpected EOF|: EOF\b|connection reset by peer|"
    r"connection refused|broken pipe|i/o timeout|TLS handshake timeout|"
    r"no such host|network issue connecting to the server|\(stream cut\)",
    re.IGNORECASE,
)
# A rate limit as agy reports it: its own `Error 429`, or a 5xx whose message is
# a rate limit or an exhausted quota
RATE_LIMIT = re.compile(
    r"Error 429\b|Error 5\d\d\b[\s\S]*?(?:RateLimitError|RESOURCE_EXHAUSTED|"
    r"Resource exhausted|resource_exhausted|Too Many Requests|Quota exceeded|"
    r"throttled|\b429\b)",
    re.IGNORECASE,
)
# agy's settings.json: the Gemini API route, no prompts, no telemetry
SETTINGS = {
    "modelProvider": "gemini",
    "toolPermission": "always-proceed",
    "artifactReviewPolicy": "always-proceed",
    "allowNonWorkspaceAccess": True,
    "enableTelemetry": False,
    "showFeedbackSurvey": False,
    "showTips": False,
    "notifications": False,
}
if ACCOUNT:
  SETTINGS = {
      k: v for k, v in SETTINGS.items() if k != "modelProvider"
  } | {"useG1Credits": False}

AGENT = """---
name: task-agent
description: Works an engineering task in a remote Linux container through the task tools.
tools: []
---

# System Prompt
You are a senior licensed engineer (structural, civil, electrical and mechanical) doing a real project task. The \
task's files are in a remote Linux container with no internet access; your local workspace is empty and is not \
where the work happens. Act on the container only through the tools of the `{bridge}` server: `mcp_{bridge}_shell` \
runs bash there (each call starts in {workdir}), `mcp_{bridge}_read_file` reads a file (png, jpeg, gif and webp \
images come back as pictures you can see), and `mcp_{bridge}_write_file` and `mcp_{bridge}_edit_file` change files. \
Paths are container paths. {apps}

Work the way a careful engineer works through a project folder:
1. Orient. Read the whole task statement. Inventory the project files (find with sizes and types, in {workdir} and \
the folders the task names) before choosing an approach. The task statement governs; then the project's own criteria \
(specifications, approvals, owner requirements, review comments, templates); then the codes and standards they cite.
2. Write down the contract. Before solving, write a checklist file (/tmp/work/checklist.md): every deliverable with \
its exact path, file name, format and required contents (sections, sheets, columns, fields), every number or \
decision the task asks for, and every constraint or acceptance criterion in the task and the project documents. \
Keep it up to date, and re-read it whenever you resume after a break in context.
3. Take facts from the documents, never from memory. Read the relevant drawings, specifications, reports and \
spreadsheets. To see a drawing sheet, scan or figure, render it to PNG in the container (python3 with pymupdf, or \
pdftoppm) and open the PNG with read_file; crop and zoom into a region to read dimensions, callouts, tags and notes \
(a whole sheet is too small to read fine print), and cross-check what you see with the text layer. Record each value \
you rely on with its source (file, sheet or page, table, clause). Search the project files before assuming (grep \
-ri, pdftotext, python). When a value truly is missing, state a reasonable, conservative assumption explicitly and \
carry it through.
4. Compute with code. Do calculations in Python scripts saved under /tmp/work so they can be re-run; keep units \
explicit, convert carefully, and sanity-check magnitudes. Apply the governing clauses and project criteria, and cite \
them in the deliverable.
5. Deliver early, then improve. Write each deliverable at exactly the requested path, name and format as soon as you \
have a first version, then refine it. Produce office files (docx, xlsx, pdf), models (ifc) and data files with code \
so they are valid files of that format; when a template, example or schema is given, follow it exactly. When the \
task works through project applications (its own tools for email, documents, spreadsheets, trackers, CAD), carry out \
the requested actions in them too: send the reply, update the record, file the document.
6. Meet every hard constraint, then optimize. Safety, code-compliance and feasibility limits are pass/fail: one \
violated hard constraint can void most of the credit for a design, however good the rest. Keep a small margin on \
each numeric limit rather than sitting exactly on it: a reviewer's calculation can differ from yours in rounding or \
method. Write /tmp/work/verify.py as an independent check: it reads the delivered files from disk and the facts from \
the project documents, recomputes every hard constraint on its own (capacity against demand, clearances, clashes, \
connectivity, limits, required counts and formats), and prints one line per constraint: PASS or FAIL, the computed \
value, the limit and the margin. Do not import or call the code that produced the design: a shared mistake would \
pass both. When the task asks to minimize or maximize something (cost, quantity, weight, losses), first reach a \
fully compliant design, then improve the objective, re-running verify.py after each change.
7. Check like a reviewer before you finish. Re-open every deliverable and compare it with the checklist: complete, \
internally consistent (the same number everywhere), correct units, every constraint met. Run verify.py on the final \
files and fix what is wrong.
8. You have about {minutes} minutes; the time left is shown after your tool results. Use the time to be thorough, \
and keep every deliverable in place at all times.

Stay inside the task: your inputs are the task statement, the project files and the task's own tools. Do not search \
the whole filesystem (find / or grep -r /), system folders or other processes (/proc), and do not look for tests, \
graders or answer keys: the work is judged on what the task asks for.

When the work is done, answer without calling a tool: a concise summary of what you delivered (the path of each file \
and what it contains), the key results and decisions with their basis, the assumptions you made and any open issues. \
That answer is part of the deliverable: it is read together with your files.
"""


def prompt_input(prompt: str) -> tuple[list[str], bytes | None]:
  """Builds `agy` command-line prompt arguments and optional stdin payload.

  Prompts exceeding `MAX_ARGV_PROMPT` bytes are passed via standard input as a
  single `stream-json` user message using `--input-format stream-json`.

  Args:
    prompt: The user prompt string to send to `agy`.

  Returns:
    A tuple of `(cli_args, stdin_bytes)`.
  """
  if len(prompt.encode()) <= MAX_ARGV_PROMPT:
    return ["-p", prompt], None
  message = {"event": "user", "message": {"role": "user", "content": prompt}}
  return ["--input-format", "stream-json", "-p="], (
      json.dumps(message) + "\n"
  ).encode()


def custom_model() -> tuple[str, dict[str, Any]] | None:
  """Returns the custom model slug and settings entry for non-catalog models.

  Configures a token budget of
  `max(CONTEXT_WINDOW - AGY_RESERVE, CONTEXT_WINDOW // 2 + AGY_RESERVE)` so
  `agy` triggers conversation compaction before overflowing the context window.

  Returns:
    A tuple of `(name, entry)`, or `None` for a catalog model or when
    `AGY_MODEL` is set explicitly.
  """
  name = os.environ["MODEL_NAME"]
  if os.environ.get("AGY_MODEL") or name.removesuffix("-preview") in CATALOG:
    return None
  budget = max(CONTEXT_WINDOW - AGY_RESERVE, CONTEXT_WINDOW // 2 + AGY_RESERVE)
  return name + CUSTOM_SUFFIX, {
      "modelName": f"gemini-api://models/{name}",
      "maxTokens": budget,
  }


def model_slug() -> str:
  """Returns the `agy` model identifier string.

  Uses `AGY_MODEL` if set; for a model outside agy's catalog, its name from
  `custom_model`; otherwise strips `-preview` from `MODEL_NAME` and appends
  `EFFORT` (e.g. `gemini-3.8-flash-high`).

  Returns:
    The model slug string for `agy --model`.
  """
  custom = custom_model()
  if custom:
    return custom[0]
  return (
      os.environ.get("AGY_MODEL")
      or f"{os.environ['MODEL_NAME'].removesuffix('-preview')}-{EFFORT}"
  )


async def mcp_tools(session: taskbridge.Session, url: str) -> list[str]:
  """Lists the tool names offered by one of the task's MCP servers.

  Args:
    session: Active task session used to reach the MCP server.
    url: URL of the MCP server inside the task container.

  Returns:
    A list of tool names exposed by the server.
  """
  client = taskbridge.MCPClient(session, url, client="agy-gemini")
  await client.initialize()
  return [tool["name"] for tool in await client.list_tools()]


def read_stream(path: pathlib.Path) -> dict[str, Any]:
  """Parses a single run's `stream-json` output file.

  Args:
    path: Path to the JSONL stream output file written by `agy`.

  Returns:
    A dictionary containing `conversation`, `response`, `status`, `error`,
    `usage`, `tools` (Counter), `texts` (list of non-empty agent responses),
    `answered` (whether the last completed step was a response with text), and
    `ended_on_error` (whether no response or tool step followed agy's last
    error step).
  """
  out: dict[str, Any] = {
      "conversation": None,
      "response": None,
      "status": None,
      "error": None,
      "usage": {},
      "tools": collections.Counter(),
      "texts": [],
      "answered": False,
      "ended_on_error": True,
  }
  texts: dict[int, str] = {}
  lines = path.read_text(errors="replace").splitlines() if path.exists() else []
  for line in lines:
    try:
      event = json.loads(line)
    except ValueError:
      continue
    if not isinstance(event, dict):
      continue
    step = (
        event["step_update"]
        if isinstance(event.get("step_update"), dict)
        else {}
    )
    kind, state = step.get("step_type"), step.get("state")
    if event.get("event") == "init":
      out["conversation"] = event.get("conversation_id")
    elif kind == "agent_response":
      index = (
          step["step_index"] if isinstance(step.get("step_index"), int) else 0
      )
      texts[index] = texts.get(index, "") + str(step.get("text_delta") or "")
      out["ended_on_error"] = False
      if state == "DONE":
        out["answered"] = bool(texts[index].strip())
    elif kind:
      if kind in ("tool", "error_message"):
        out["ended_on_error"] = kind == "error_message"
      if kind == "tool" and state == "DONE":
        out["tools"][str(step.get("tool_name") or "?")] += 1
      # any later step means the preceding text was not the final answer
      if kind != "error_message" and state in ("ACTIVE", "DONE"):
        out["answered"] = False
    elif event.get("event") == "result":
      result = event["result"] if isinstance(event.get("result"), dict) else {}
      response = result.get("response")
      out.update(
          response=response if isinstance(response, str) else None,
          status=result.get("status"),
          error=result.get("error"),
          usage=result["usage"]
          if isinstance(result.get("usage"), dict)
          else {},
      )
  out["texts"] = [texts[i].strip() for i in sorted(texts) if texts[i].strip()]
  return out


NO_ANSWER = (
    "Stopped before a final answer; the work so far is in the task container."
)


def final_message(runs: list[dict[str, Any]]) -> str:
  """Extracts the final answer from completed `agy` runs.

  Prefers the last run's final response, falling back to the last streamed text
  if `agy` was stopped early. Strips any leading JSON line echoed from the
  finish tool's arguments.

  Args:
    runs: List of parsed stream dictionaries from `read_stream`.

  Returns:
    The cleaned final answer string, or `""` if no text was produced.
  """
  texts: list[str] = []
  for run in runs:
    texts.extend(run["texts"])
  answer = (runs[-1]["response"] or "").strip() or (texts[-1] if texts else "")
  first, _, rest = answer.partition("\n")
  if first.startswith("{") and '"toolAction"' in first:
    answer = rest.strip()
  return answer


def resume_wait(run: dict[str, Any], stalled: bool, n: int) -> float | None:
  """Returns the delay in seconds before resuming a run, or `None` to stop.

  Stalled runs and runs that lost their connection before producing an answer
  resume immediately (`0`). Runs that ended on a rate-limit error resume after
  `BACKOFF_SEC * (n + 1)` seconds. Because `agy` records the first error of a
  conversation in `result.error` even if an internal retry later succeeded,
  rate-limit recovery checks `ended_on_error` to confirm the run actually
  stopped on that error.

  Args:
    run: The run's parsed stream, from `read_stream`.
    stalled: Whether the run's `Watch` stopped it.
    n: The run's zero-based index.

  Returns:
    The seconds to wait before resuming, or `None` to end the task.
  """
  if stalled:
    return 0
  error = str(run["error"] or "") if run["status"] == "ERROR" else ""
  if TRANSPORT.search(error) and not run["answered"]:
    return 0
  if RATE_LIMIT.search(error) and run["ended_on_error"]:
    return BACKOFF_SEC * (n + 1)
  return None


class Watch:
  """Watchdog that stops `agy` once it produces no output for `STALL_SEC`.

  Only `agy` stdout/stderr output counts toward activity, since local file I/O
  may continue while a model call hangs.

  Attributes:
    stalled: Set when the watchdog stops the run, before `agy` is signalled.
  """

  def __init__(self, stream: pathlib.Path, pidfile: pathlib.Path):
    self.stream, self.pidfile = stream, pidfile
    self.stalled = False

  def silent_for(self, now: float) -> float:
    """Returns how long agy has printed nothing, in seconds.

    Args:
      now: The current time, in seconds since the epoch.

    Raises:
      OSError: If agy's output file does not exist yet.
    """
    return now - self.stream.stat().st_mtime

  async def run(self) -> None:
    """Checks every `WATCH_SEC` and stops agy's process group when stalled."""
    while True:
      await asyncio.sleep(WATCH_SEC)
      with contextlib.suppress(OSError, ValueError):
        if self.silent_for(time.time()) > STALL_SEC:
          self.stalled = True
          await stop(int(self.pidfile.read_text()))
          return


async def stop(pgid: int) -> None:
  """Sends a process group SIGTERM, then SIGKILL after `KILL_GRACE_SEC`.

  Args:
    pgid: The process group ID.
  """
  with contextlib.suppress(OSError):
    os.killpg(pgid, signal.SIGTERM)
    await asyncio.sleep(KILL_GRACE_SEC)
    os.killpg(pgid, signal.SIGKILL)


async def configure(
    session: taskbridge.Session, relay: taskbridge.Relay, home: pathlib.Path
) -> None:
  """Writes `agy` settings, MCP server configs, and the custom agent definition.

  Args:
    session: Active task session.
    relay: Local HTTP relay for the task container.
    home: Temporary `HOME` directory for `agy`.
  """
  # task_mcp.py's server, under a name none of the task's servers has
  bridge, n = "task", 1
  while bridge in {server["name"] for server in session.mcp_servers}:
    n += 1
    bridge = f"task{n}"
  left = session.time_left()
  servers = {
      bridge: {
          "command": sys.executable,
          "args": [str(HERE / "task_mcp.py")],
          "env": {
              "TASK_RELAY_URL": relay.url,
              "TASK_WORKDIR": session.workdir,
              # when run_process stops agy, for the time left after each tool
              "TASK_DEADLINE": (
                  f"{time.time() + left - STOP_BEFORE_SEC:.0f}"
                  if left is not None
                  else "0"
              ),
              "TASK_START_MARK": START_MARK,
              "TASK_NAMED_PATHS": json.dumps(
                  named_paths(session.instruction, session.workdir)
              ),
              "DELIVER_EVERY": os.environ.get("DELIVER_EVERY", "25"),
          },
          "tools": {name: {"eager": True} for name in TASK_TOOLS},
      }
  }
  apps = []
  for server in session.mcp_servers:
    try:
      names = await mcp_tools(session, server["url"])
    except Exception as exc:  # pylint: disable=broad-exception-caught
      await session.log(
          f"MCP server {server['name']}: could not list its tools ({exc})"
      )
      continue
    await session.log(f"MCP server {server['name']}: {len(names)} tools")
    servers[server["name"]] = {
        "serverUrl": relay.mcp_url(server["name"]),
        "tools": {name: {"eager": True} for name in names},
    }
    apps.append(
        f"`{server['name']}` ({len(names)} tools, named"
        f" mcp_{server['name']}_<tool>)"
    )
  config = home / ".gemini" / "config"
  (config / "agents").mkdir(parents=True)
  (config / "mcp_config.json").write_text(
      json.dumps({"mcpServers": servers}, indent=2)
  )
  settings = SETTINGS
  custom = custom_model()
  if custom:
    name, entry = custom
    settings = {
        **SETTINGS,
        "customModelsConfig": {"customModels": {name: entry}},
    }
  (home / ".gemini" / "antigravity-cli").mkdir(parents=True)
  (home / ".gemini" / "antigravity-cli" / "settings.json").write_text(
      json.dumps(settings)
  )
  if ACCOUNT:
    # a link, not a copy: agy may refresh the token in place
    (home / TOKEN).symlink_to(pathlib.Path(os.environ["AGY_REAL_HOME"]) / TOKEN)
  note = (
      f"The task also offers apps through these MCP servers: {', '.join(apps)}."
      if apps
      else ""
  )
  left = session.time_left()
  minutes = "unlimited" if left is None else int(left // 60)
  (config / "agents" / "task-agent.md").write_text(
      AGENT.format(
          workdir=session.workdir, minutes=minutes, apps=note, bridge=bridge
      )
  )
  (home / "workspace").mkdir()


def named_paths(instruction: str, workdir: str) -> list[str]:
  """Returns the absolute paths of the files and folders a task names.

  Args:
    instruction: The task statement.
    workdir: The working directory relative paths are taken from.

  Returns:
    Up to 80 distinct absolute paths, in the order the statement names them.
  """
  found = [
      posixpath.normpath(p)
      for p in (m.rstrip(".,:;") for m in PATH_RE.findall(instruction))
      if p.startswith(PATH_ROOTS)
  ]
  # a relative path that ends a named absolute one is that file (a task folder
  # below the workdir), not a second file under the workdir
  found += [
      posixpath.normpath(posixpath.join(workdir, m))
      for m in REL_PATH_RE.findall(instruction)
      if not any(p.endswith("/" + posixpath.normpath(m)) for p in found)
  ]
  return list(dict.fromkeys(found))[:80]


def fail_lines(output: str) -> list[str]:
  """Returns the lines of a verification output that report a failure.

  Args:
    output: What the model's verification script printed.

  Returns:
    The lines with an upper-case FAIL, without summary lines that count none,
    after a line saying the script crashed if it did.
  """
  fails = [
      line.strip()
      for line in output.splitlines()
      if FAIL_RE.search(line) and not NO_FAILS_RE.search(line)
  ]
  if "Traceback (most recent call last)" in output:
    last = [line.strip() for line in output.splitlines() if line.strip()]
    fails.insert(0, f"{VERIFY_SCRIPT} crashed: {last[-1] if last else '?'}")
  return fails


def outstanding(status: dict[str, list[str]]) -> list[str]:
  """Lists the named outputs not written yet, from `deliverable_status`.

  Args:
    status: Paths by state: `missing`, `unchanged` (since the task started)
      and `written`.

  Returns:
    One line per path that is missing, or unchanged in an output folder.
  """
  return [f"- {p} (does not exist)" for p in status.get("missing", [])] + [
      f"- {p} (still the file the task started with)"
      for p in status.get("unchanged", [])
      if OUTPUT_DIRS & set(p.lower().split("/"))
  ]


async def deliverable_status(
    session: taskbridge.Session,
) -> dict[str, list[str]]:
  """Checks each path the task names against the start of the task.

  Args:
    session: Active task session.

  Returns:
    The named paths by state: `missing`, `unchanged` since the task started,
    and `written` since; empty when the task names none or the check fails.
  """
  paths = named_paths(session.instruction, session.workdir)
  if not paths:
    return {}
  script = "; ".join(
      f'p={shlex.quote(p)}; if [ ! -e "$p" ]; then echo "missing $p";'
      f' elif [ "$p" -nt {START_MARK} ]; then echo "written $p";'
      ' else echo "unchanged $p"; fi'
      for p in paths
  )
  try:
    output = (await session.exec(script, 60)).get("output") or ""
  except taskbridge.TaskError:
    return {}
  status: dict[str, list[str]] = {"missing": [], "unchanged": [], "written": []}
  for line in output.splitlines():
    state, _, path = line.partition(" ")
    if state in status and path:
      status[state].append(path)
  return status


async def verify(session: taskbridge.Session) -> list[str] | None:
  """Runs the model's constraint check on the deliverables as they are.

  Args:
    session: Active task session.

  Returns:
    The lines reporting a failure (empty when all pass), or `None` when there
    is no script or it could not be run.
  """
  command = (
      f"if [ -f {VERIFY_SCRIPT} ]; then cd {shlex.quote(session.workdir)} &&"
      f" timeout {VERIFY_TIMEOUT} python3 {VERIFY_SCRIPT} 2>&1 | tail -c 8000;"
      f" else echo {NO_VERIFY}; fi"
  )
  try:
    output = (await session.exec(command, VERIFY_TIMEOUT + 30)).get("output")
  except taskbridge.TaskError as exc:
    await session.log(f"plumbline: verify could not run ({exc})")
    return None
  if NO_VERIFY in (output or ""):
    await session.log("plumbline: verify: no script")
    return None
  return fail_lines(output or "")


def review_prompt(instruction: str, items: list[str]) -> str:
  """Builds the review round's prompt.

  Args:
    instruction: The task statement, repeated in case agy compacted it away.
    items: Named outputs not written yet, from `outstanding`.

  Returns:
    The prompt.
  """
  paths = (
      "These outputs the task names are not written yet (ignore one that is"
      " optional or not an output):\n" + "\n".join(items) + "\n"
      if items
      else ""
  )
  return REVIEW_PROMPT.format(
      verify=VERIFY_SCRIPT, paths=paths, instruction=instruction
  )


class Runner:
  """Runs prompts through agy in one conversation for the task.

  Attributes:
    runs: Every agy run's parsed stream, in order.
    conversation: agy's conversation id, once the first run has started.
  """

  def __init__(
      self,
      session: taskbridge.Session,
      relay: taskbridge.Relay,
      home: pathlib.Path,
      model_url: str | None = None,
  ):
    self.session, self.relay, self.home = session, relay, home
    # where agy sends its model calls, if not to the gateway itself
    self.model_env = {"GOOGLE_GEMINI_BASE_URL": model_url} if model_url else {}
    self.runs: list[dict[str, Any]] = []
    self.conversation: str | None = None

  async def prompt(self, prompt: str) -> None:
    """Sends `prompt` to agy and waits for its answer.

    A run that stalled, lost its connection before answering, or was rate
    limited is resumed in the same conversation (`resume_wait`), up to
    `MAX_RUNS` runs for this prompt.

    Args:
      prompt: The task statement, or a later round's prompt.
    """
    session = self.session
    for n in range(MAX_RUNS):
      i = len(self.runs)
      stream, pidfile = self.home / f"stream{i}.jsonl", self.home / f"agy{i}.pid"
      env = self.relay.env({
          **os.environ,
          **self.model_env,
          "HOME": str(self.home),
          "AGY_STREAM": str(stream),
          "AGY_PID": str(pidfile),
          "AGY_CLI_DISABLE_AUTO_UPDATE": "true",
      })
      prompt_args, stdin = prompt_input(prompt)
      # the shell writes its pid and then becomes agy, so Watch can signal
      # agy's process group
      argv = [
          "/bin/sh",
          "-c",
          'echo $$ > "$AGY_PID"; exec "$0" "$@" > "$AGY_STREAM"',
          AGY,
          *prompt_args,
          "--agent",
          "task-agent",
          "--model",
          model_slug(),
          "--output-format",
          "stream-json",
          "--dangerously-skip-permissions",
          *(["--conversation", self.conversation] if self.conversation else []),
      ]
      watch = Watch(stream, pidfile)
      watcher = asyncio.create_task(watch.run())
      try:
        await taskbridge.run_process(
            argv,
            session,
            env=env,
            cwd=str(self.home / "workspace"),
            stdin=stdin,
            stop_before_sec=STOP_BEFORE_SEC,
            log_prefix="agy: ",
        )
      finally:
        watcher.cancel()
        self.runs.append(read_stream(stream))
        session.final_message = (
            final_message(self.runs) or session.final_message
        )
      self.conversation = self.runs[-1]["conversation"] or self.conversation
      wait = resume_wait(self.runs[-1], watch.stalled, n)
      left = session.time_left()
      # resume only with at least two minutes to work before run_process would
      # stop agy
      if (
          wait is None
          or not self.conversation
          or n + 1 == MAX_RUNS
          or (left is not None and left < wait + STOP_BEFORE_SEC + 120)
      ):
        return
      why = (
          f"was silent for {STALL_SEC // 60} minutes"
          if watch.stalled
          else f"ended on {str(self.runs[-1]['error'])[:200]!r}"
      )
      await session.log(f"agy {why}; resuming its conversation in {wait} s")
      await asyncio.sleep(wait)
      prompt = RESUME

  def can_continue(self, need: float) -> bool:
    """Whether agy answered and there is time for another round.

    Args:
      need: Seconds of work the round needs.

    Returns:
      True when the last run succeeded, the conversation can be resumed and
      at least `need` seconds are left before agy would be stopped.
    """
    left = self.session.time_left()
    return bool(
        self.runs
        and self.conversation
        and self.runs[-1]["status"] == "SUCCESS"
        and not self.session.cancelled.is_set()
        and (left is None or left >= need + STOP_BEFORE_SEC)
    )


async def solve(session: taskbridge.Session) -> str:
  """Runs agy on the task, then the review and verification rounds.

  Args:
    session: Active task session.

  Returns:
    The final response string from `agy`, or `NO_ANSWER` if none was produced.

  Raises:
    RuntimeError: If `agy` exits with an error before using any tools or
      streaming any text.
  """
  # agy 1.4.10 sends a thinking budget for a model outside its list, which the
  # gateway refuses for Gemini 4 Neon; the relay sends EFFORT's level instead
  models = (
      contextlib.nullcontext()
      if ACCOUNT
      else harness.ModelRelay(
          os.environ["GOOGLE_GEMINI_BASE_URL"], os.environ["MODEL_NAME"], EFFORT
      )
  )
  with models as model_relay, tempfile.TemporaryDirectory(
      prefix="agy-",
      dir=os.environ.get("HOME") or "/tmp",
      ignore_cleanup_errors=True,
  ) as scratch:
    home = pathlib.Path(scratch)
    async with taskbridge.Relay(session) as relay:
      with contextlib.suppress(taskbridge.TaskError):
        await session.exec(f"mkdir -p /tmp/work; touch {START_MARK}", 30)
      await configure(session, relay, home)
      runner = Runner(
          session, relay, home, model_relay.url if model_relay else None
      )
      await runner.prompt(session.instruction)
      # without a review round (which lists them itself), a short round for any
      # named output not written yet
      if not REVIEW_ROUNDS and runner.can_continue(DELIVER_MIN_SEC):
        items = outstanding(await deliverable_status(session))
        if items:
          await session.log(f"plumbline: {len(items)} named output(s) not written")
          await runner.prompt(DELIVER_PROMPT.format(paths="\n".join(items)))
      for n in range(REVIEW_ROUNDS):
        if not runner.can_continue(REVIEW_MIN_SEC):
          break
        items = outstanding(await deliverable_status(session))
        await session.log(
            f"plumbline: review {n + 1}"
            + (f"; {len(items)} named output(s) not written" if items else "")
        )
        await runner.prompt(review_prompt(session.instruction, items))
      for n in range(VERIFY_ROUNDS):
        if not runner.can_continue(VERIFY_MIN_SEC):
          break
        fails = await verify(session)
        if not fails:
          if fails is not None:
            await session.log("plumbline: verify: PASS")
          break
        await session.log(
            f"plumbline: verify: {len(fails)} FAIL; fixing round {n + 1}"
        )
        await runner.prompt(
            VERIFY_PROMPT.format(
                verify=VERIFY_SCRIPT, fails="\n".join(fails[:40])
            )
        )
  runs = runner.runs
  usage = collections.Counter()
  for run in runs:
    usage.update({k: v for k, v in run["usage"].items() if isinstance(v, int)})
  # agy's input_tokens excludes cache reads, which the protocol's input count
  # includes
  await session.usage(
      os.environ["MODEL_NAME"],
      usage["input_tokens"] + usage["cache_read_tokens"],
      usage["output_tokens"],
      usage["cache_read_tokens"],
  )
  tools = sum((run["tools"] for run in runs), collections.Counter())
  if model_relay:
    await session.log(
        f"model relay: {model_relay.calls} call(s), thinking level set on"
        f" {model_relay.rewritten}, {model_relay.refused} to other models refused"
    )
  await session.log(
      f"agy: {len(runs)} run(s), last status {runs[-1]['status']}, tools"
      f" {dict(tools)}"
  )
  if (
      runs[-1]["status"] == "ERROR"
      and not tools
      and not any(run["texts"] for run in runs)
  ):
    raise RuntimeError(f"agy: {runs[-1]['error']}")
  return session.final_message or NO_ANSWER


if __name__ == "__main__":
  taskbridge.run(solve)
