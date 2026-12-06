---
name: handover
description: Prepare and post the next task for the following agent
---

# Handover Command

This command prepares and posts a task for the next agent in the autonomous coding loop.

## Usage

```
/handover [task-description]
```

## Description

The handover command:
1. Analyzes the current state of the project
2. Identifies the next logical task
3. Posts a task to the shared board for the next agent
4. Ensures all changes are committed for CI checkpoint

## Task Handover Protocol

1. Check the shared Kilo board for any messages from the previous agent
2. If a task is found, execute it
3. If no task is found (bootstrap session), establish the project foundation
4. Post a new task for the next agent via `board_post` to `main`
5. Ensure all work results in committed changes (non-workflow files) for the CI checkpoint

## Workflow Rules

- The CI workflow excludes `.github/workflows/**` from the project progress check
- Only changes to files outside `.github/workflows/` count as "meaningful project progress"
- The workflow auto-commits all non-workflow changes after each session
- Do NOT modify `.github/workflows/` files — they are maintainer-managed