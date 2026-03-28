# Atomic Config Writes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Prevent partial writes from corrupting user settings and prompt override files by adding a shared atomic text write helper and routing YAML persistence through it.

**Architecture:** Add a small utility in `opencontext/utils/file_utils.py` that performs temp-file write plus atomic replace. Keep YAML serialization in the existing config/prompt modules; only centralize the final write-to-disk step.

**Tech Stack:** Python 3, `unittest`, `yaml`, standard library file APIs

---

### Task 1: Add tests for shared atomic text writes

**Files:**
- Create: `tests/test_atomic_writes.py`
- Modify: `opencontext/utils/file_utils.py`

- [ ] **Step 1: Write failing tests for the new helper**

Cover:
- writing a brand-new file
- overwriting an existing file
- cleaning up temp files when replace fails

- [ ] **Step 2: Run test file to confirm failure**

Run: `python3 -m unittest tests.test_atomic_writes -v`
Expected: failure because `atomic_write_text_file` does not exist yet

- [ ] **Step 3: Implement `atomic_write_text_file` in `opencontext/utils/file_utils.py`**

Requirements:
- create parent directory
- use a temp file in the target directory
- flush and fsync before replace
- `os.replace(...)` target swap
- cleanup on failure

- [ ] **Step 4: Run tests again**

Run: `python3 -m unittest tests.test_atomic_writes -v`
Expected: helper tests pass

### Task 2: Route settings and prompt persistence through the shared helper

**Files:**
- Modify: `opencontext/config/config_manager.py`
- Modify: `opencontext/config/prompt_manager.py`
- Modify: `tests/test_atomic_writes.py`

- [ ] **Step 1: Write failing integration tests**

Cover:
- `ConfigManager.save_user_settings()` writes merged YAML to disk through the helper
- `PromptManager.save_prompts()` writes prompt YAML and preserves multiline formatting behavior

- [ ] **Step 2: Run test file to confirm failure**

Run: `python3 -m unittest tests.test_atomic_writes -v`
Expected: integration assertions fail while call sites still use direct writes

- [ ] **Step 3: Update the persistence call sites**

Requirements:
- serialize YAML to a string first
- pass the string into `atomic_write_text_file(...)`
- preserve existing logging and in-memory merge behavior

- [ ] **Step 4: Run tests again**

Run: `python3 -m unittest tests.test_atomic_writes -v`
Expected: all tests pass

- [ ] **Step 5: Review diff for accidental scope creep**

Check:
- only the shared helper and intended save paths changed
- no serialization behavior changed except the write mechanism
