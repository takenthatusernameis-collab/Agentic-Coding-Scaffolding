---
name: scaffolding-helper
description: Helper skill for scaffolding tasks
---

# Scaffolding Helper Skill

This skill provides specialized instructions and workflows for scaffolding tasks.

## When to Use

- Creating new project structures
- Generating boilerplate code
- Setting up new modules with tests
- Configuring development environments

## Workflows

### Creating a New Module

1. Create the module file with proper structure
2. Add `__all__` export list
3. Create corresponding test file
4. Run `make refresh-scaffold` to update scaffold.sh
5. Run tests to verify

### Adding a New Utility Module

1. Follow the existing `_utils.py` naming pattern
2. Wrap stdlib functionality with input validation
3. Include comprehensive docstrings
4. Add type hints
5. Create test file with `test_` prefix
6. Ensure public API is in `__all__`

## Best Practices

- Keep modules focused on a single responsibility
- Follow the existing code style and patterns
- Write tests for all public functions
- Update scaffold.sh after adding new modules
- Run `make test`, `make lint`, `make typecheck` before committing