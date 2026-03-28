# Atomic Config Writes Design

**Date:** 2026-03-25

## Goal

Prevent partial writes from corrupting user-managed YAML files when MineContext saves settings or prompt overrides.

## Problem

`ConfigManager.save_user_settings()` and `PromptManager.save_prompts()` currently write directly to their destination files with `open(..., "w")`.

If the process exits or crashes while writing, users can be left with truncated or invalid YAML. These files are user-facing state, so corruption is costly and confusing.

## Options Considered

### 1. Keep direct writes and improve error handling

- Smallest change.
- Does not solve the real problem: interrupted writes can still leave broken files behind.

### 2. Implement temp-file-and-replace logic separately in each caller

- Solves the corruption problem.
- Duplicates tricky file-writing behavior across modules.

### 3. Add a shared atomic text write helper and reuse it

- Solves the corruption problem.
- Centralizes the behavior in one tested utility.
- Makes future adoption easy for other write paths.

## Decision

Use option 3.

Add a shared `atomic_write_text_file()` helper in `opencontext/utils/file_utils.py` and use it in:

- `ConfigManager.save_user_settings()`
- `PromptManager.save_prompts()`

## Behavior

The helper should:

1. Create the target directory if needed.
2. Write content to a temporary file in the same directory.
3. Flush and fsync the temporary file.
4. Replace the target path with `os.replace(...)`.
5. Clean up the temporary file on failure.
6. Return `True` on success and `False` on failure.

Using the same directory matters because `os.replace(...)` is only reliably atomic within the same filesystem.

## Scope

Included:

- Shared atomic text writer
- Integration for settings and prompt persistence
- Tests covering helper behavior and integration points

Excluded:

- Binary file writes
- Broader refactors of all write paths in the repository
- Changing serialization formats

## Verification

- Unit tests prove atomic helper writes and overwrites correctly.
- Integration tests confirm settings and prompts are saved through the new helper.
- Existing file contents remain valid YAML after save operations.
