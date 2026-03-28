# CLI Version Output Design

**Date:** 2026-03-27

## Goal

Add `opencontext --version` so the CLI prints the package version and exits successfully.

## User-Facing Behavior

- Supported entrypoint: `opencontext --version`
- Output goes to `stdout`
- Output format is `opencontext <version>`
- Exit code is `0`
- The command should not initialize logging, load config, mount static files, or start any service
- The command should succeed even if optional runtime dependencies for the web/server path are not installed

## Current Constraints

The current CLI module at `opencontext/cli.py` imports `uvicorn`, `fastapi`, routing modules, logging helpers, and constructs the ASGI app at module import time. That means even a trivial metadata command risks:

- failing due to missing runtime dependencies
- printing unrelated startup output
- doing work before argument parsing

That behavior conflicts with the expected semantics of `--version`.

## Options Considered

### 1. Add `--version` directly to the existing parser only

- Smallest textual change
- Not sufficient because import-time side effects still happen before parsing

### 2. Keep `opencontext/cli.py`, but make it import-light and lazy

- Move heavy imports into functions
- Replace import-time ASGI app construction with a factory function
- Add `argparse` version handling backed by `opencontext.__version__`
- Keeps the public entrypoint stable and minimizes scope

### 3. Split the CLI into a tiny wrapper plus a separate runtime module

- Clean separation of concerns
- More refactor than this feature needs

## Decision

Use option 2.

Keep `opencontext/cli.py` as the public entrypoint, but refactor it so import-time work is limited to standard-library parsing plus version metadata access.

## Architecture

### Version metadata source

Use `opencontext.__version__` as the single source of truth. Do not duplicate the version string in `cli.py`.

### Argument parsing

Use `argparse` global option handling for `--version`. The parser should be callable with an optional argv list so tests can exercise parsing more directly if needed.

### Lazy runtime initialization

Move heavy imports behind runtime functions:

- web framework imports
- router imports
- logging helpers
- `OpenContext`
- startup-only app construction

Create an app factory instead of constructing the ASGI app at import time. Multi-worker startup should use the factory path rather than an import-time `app` object.

## Testing Strategy

Use subprocess-style tests so the behavior matches the real console experience.

Minimum coverage:

1. `python3 -m opencontext.cli --version` returns exit code `0`
2. `stdout` is exactly `opencontext 0.1.0` plus newline
3. `stderr` is empty
4. The command still succeeds when `fastapi` and `uvicorn` imports are intentionally blocked during the version path

## Non-Goals

- Adding `opencontext version`
- Changing how `start` works beyond what is required for lazy initialization
- Changing package versioning or release tooling
