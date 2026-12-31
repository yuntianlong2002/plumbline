# plumbline

An engineering harness for Physical-Engineering's Last Exam, built on the kit's
`agy-gemini` sample: the Antigravity CLI (`agy` 1.4.10) runs the agent loop and
acts on the task container only through `task_mcp.py`'s tools (its own local
tools are off, `tools: []`). The entry runs `google-cloud/gemini-4-neon`.

plumbline adds:

| Addition | Where | What it does |
|---|---|---|
| Engineer's working method | `serve.py` `AGENT` | Orient, write the contract (`/tmp/work/checklist.md`), take facts from the documents (render drawings to PNG and look), compute with code, deliver early, meet every hard constraint with a small margin before optimizing, write an independent `/tmp/work/verify.py`, check like a reviewer. |
| Delivery gate | `serve.py` `outstanding` | After agy's answer, outputs the task names that are not written yet get one round in the same conversation. |
| Verification gate | `serve.py` `verify` | The harness runs `verify.py` on the deliverables as they are; FAIL lines (or a crash) go back to the model for one fixing round. |
| Time left | `task_mcp.py` `notes` | `[N minutes left]` after every tool result. |
| Deliverable reminders | `task_mcp.py` `unwritten` | Every `DELIVER_EVERY` tool calls, outputs the task names that are missing or unchanged since the start (at most 3 reminders each). |
| Scope guard | `task_mcp.py` `refusal` | Refuses commands that read other processes (`/proc`) or search the whole filesystem. |
| Model relay | `harness.py` | `agy` sends a thinking budget for models outside its own list, which the competition's gateway answers `400` for Gemini 4 Neon. The relay on 127.0.0.1 sends the level `AGY_EFFORT` instead, and refuses `agy`'s side calls to other models. |

Settings (environment): `VERIFY_ROUNDS` (1), `REVIEW_ROUNDS` (0: a full review
round, off because it cost tokens and changed no outcome on the first dev
tasks), `DELIVER_EVERY` (25), plus the sample's `AGY_EFFORT` (high) and
`AGY_MODEL`.

## Where `artifacts/` came from

The 29 dev tasks were run once each with Gemini 4 Neon at high effort, through
`eval/run.py --url`, on a developer machine where `agy` 1.6.x used the
developer's own Antigravity sign-in (`AGY_ACCOUNT=1`) instead of an API key.
The kit therefore records no harness digest in `manifest.json`. The prompts,
gates and tools are the ones in this commit; `harness.py` was added after those
runs and changes only how model calls reach the gateway. Rubric tasks were
graded locally by `gemini-3.8-flash`.

In that mode there is no `modelProvider`, AI credits are off (`useG1Credits:
false`), and each task gets a temporary `HOME` that links to the sign-in's token
file in `AGY_REAL_HOME`. Entry runs never set it.

Built on the kit's `agy-gemini` sample (Copyright 2026 Google LLC, Apache-2.0);
the modified files say so in their headers.
