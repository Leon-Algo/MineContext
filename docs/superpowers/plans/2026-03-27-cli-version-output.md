# CLI Version Output Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `opencontext --version` with exact `stdout` output and zero startup side effects, while keeping the command functional even when web/server runtime dependencies are unavailable.

**Architecture:** Refactor `opencontext/cli.py` into a lightweight import-time module that only depends on stdlib parsing and `opencontext.__version__`. Move heavy imports and ASGI app construction behind runtime helpers, then use `argparse` version handling plus an app factory for the `start` path.

**Tech Stack:** Python 3, `argparse`, `unittest`, `subprocess`, standard library temp files/env controls

---

## File Structure

- `opencontext/cli.py`
  - Keep as the public CLI entrypoint
  - Add lightweight `--version` support
  - Remove import-time dependency on web/runtime modules
  - Introduce lazy app creation for the start flow
- `tests/test_cli_version.py`
  - Subprocess-level tests for real CLI behavior

---

### Task 1: Add failing CLI version tests

**Files:**
- Create: `tests/test_cli_version.py`
- Modify: `tests/__init__.py` only if needed for test discovery

- [ ] **Step 1: Write the failing subprocess test for the happy path**

Create a test that runs:

```python
result = subprocess.run(
    [sys.executable, "-m", "opencontext.cli", "--version"],
    capture_output=True,
    text=True,
    cwd=project_root,
)
```

Assert:

```python
self.assertEqual(result.returncode, 0)
self.assertEqual(result.stdout, "opencontext 0.1.0\n")
self.assertEqual(result.stderr, "")
```

- [ ] **Step 2: Write the failing subprocess test for dependency-light behavior**

Create a temporary `sitecustomize.py` that blocks imports of `fastapi` and `uvicorn`:

```python
import builtins
_real_import = builtins.__import__

def guarded_import(name, *args, **kwargs):
    if name in {"fastapi", "uvicorn"} or name.startswith("fastapi."):
        raise ImportError(f"blocked import: {name}")
    return _real_import(name, *args, **kwargs)

builtins.__import__ = guarded_import
```

Run the same version command in a subprocess with `PYTHONPATH` prefixed by the temp directory containing `sitecustomize.py`.

Assert:

```python
self.assertEqual(result.returncode, 0)
self.assertEqual(result.stdout, "opencontext 0.1.0\n")
```

- [ ] **Step 3: Run the test file to confirm it fails**

Run:

```bash
python3 -m unittest tests.test_cli_version -v
```

Expected:
- current CLI either rejects `--version`, imports runtime dependencies too early, or produces extra output before printing the version

---

### Task 2: Refactor the CLI to make the version path lightweight

**Files:**
- Modify: `opencontext/cli.py`

- [ ] **Step 1: Make top-level imports lightweight**

At module import time, keep only:

```python
import argparse
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from opencontext import __version__
```

Move these imports behind functions:

```python
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from opencontext.server.api import router as api_router
from opencontext.server.opencontext import OpenContext
from opencontext.utils.logging_utils import get_logger, setup_logging
```

- [ ] **Step 2: Add parser-level version support**

Update `parse_args` to accept an optional argv list and add:

```python
parser.add_argument(
    "--version",
    action="version",
    version=f"opencontext {__version__}",
)
```

Signature target:

```python
def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    ...
    return parser.parse_args(argv)
```

- [ ] **Step 3: Replace import-time ASGI app creation with a factory**

Create a factory in `opencontext/cli.py` similar to:

```python
def create_app():
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.staticfiles import StaticFiles
    from opencontext.server.api import router as api_router

    app = FastAPI(title="OpenContext", version=__version__, lifespan=lifespan)
    ...
    app.include_router(api_router)
    return app
```

Move static mounting logic to a helper that accepts the app instance instead of mutating a module-global app at import time.

- [ ] **Step 4: Update the start path to use lazy imports**

Refactor:

- `_initialize_context_lab()` imports `OpenContext` inside the function
- `_setup_logging()` imports logging helpers inside the function
- `handle_start()` acquires a logger inside the function instead of using a module-global logger
- `start_web_server()` imports `uvicorn` lazily

For multi-worker startup, switch from import-string app object to factory mode:

```python
uvicorn.run(
    "opencontext.cli:create_app",
    host=host,
    port=port,
    log_level="info",
    workers=workers,
    factory=True,
)
```

For single-worker startup, create the app once:

```python
app = create_app()
app.state.context_lab_instance = context_lab_instance
uvicorn.run(app, host=host, port=port, log_level="info")
```

- [ ] **Step 5: Keep the no-command error path unchanged**

After parsing, `main()` should still report the existing error when no command is provided and `--version` was not requested.

---

### Task 3: Verify the final behavior and guard against regressions

**Files:**
- Modify: `tests/test_cli_version.py` only if assertions need tightening after implementation

- [ ] **Step 1: Re-run the CLI version tests**

Run:

```bash
python3 -m unittest tests.test_cli_version -v
```

Expected:
- all tests pass

- [ ] **Step 2: Run a manual smoke check for output**

Run:

```bash
python3 -m opencontext.cli --version
```

Expected:

```text
opencontext 0.1.0
```

No other output should appear.

- [ ] **Step 3: Run a manual smoke check for help**

Run:

```bash
python3 -m opencontext.cli --help
```

Expected:
- usage text includes `--version`
- no server startup occurs

- [ ] **Step 4: Review the final diff for scope discipline**

Confirm:
- only `opencontext/cli.py` and the new CLI tests changed
- no unrelated runtime behavior was refactored
- version string still comes from `opencontext.__version__`
