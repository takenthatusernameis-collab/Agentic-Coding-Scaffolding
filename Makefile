# Makefile for Agentic Coding Scaffolding
# Common developer commands for project management

.PHONY: test test-full lint typecheck run scaffold refresh-scaffold clean help pre-commit-install pre-commit-run verify doctest setup-dev audit-contracts coverage

## Install the project with its development dependencies (ruff, mypy, pytest)
## Fresh checkouts and CI runners start without ruff/mypy, so `make lint` and
## `make typecheck` cannot run until this target has been used once.
setup-dev:
	@echo "Installing development dependencies..."
	@python -m pip install -e ".[dev]"

## Run the full test suite unconditionally (use for periodic gates and after editing tests/)
test-full:
	@echo "Running full test suite..."
	@if command -v pytest >/dev/null 2>&1; then 		pytest tests/ -v; 	else 		python -m unittest discover tests/ -v; 	fi

## Run the Python test suite using pytest (falling back to unittest if pytest is unavailable)
test:
	@echo "Running tests..."
	@python tools/verify_state_delta.py --probe >/dev/null 2>&1; \
	rc=$$?; \
	if [ $$rc -eq 0 ]; then \
		echo "Working tree clean and already verified at current checkpoint; skipping smoke test."; \
	elif [ $$rc -eq 1 ]; then \
		echo "Working tree clean; no source-relevant file changed since the last verified checkpoint; skipping smoke test."; \
	elif [ -z "$$(git status --porcelain -- . ':!.kilo/last_verified.checkpoint' 2>/dev/null)" ]; then \
		echo "Working tree clean; running public API smoke test and doctests (full suite skipped)."; \
		python -m unittest tests.test_public_api tests.test_doctests; \
	else \
		echo "Working tree dirty; selecting targeted tests for changed source..."; \
		SELECTION=$$(python tools/select_tests.py --from-git --include-untracked); \
		case "$$SELECTION" in \
			FULL_SUITE) \
				echo "Full-suite trigger detected; running full test suite."; \
				if command -v pytest >/dev/null 2>&1; then \
					pytest tests/ -v; \
				else \
					python -m unittest discover tests/ -v; \
				fi; \
				;; \
			*) \
				if [ -n "$$SELECTION" ]; then \
					echo "Running targeted tests: $$SELECTION"; \
					python -m unittest $$SELECTION; \
				else \
					echo "No targeted tests selected; running smoke tests."; \
					python -m unittest tests.test_public_api tests.test_doctests; \
				fi; \
				;; \
		esac; \
	fi

## Run the doctest suite that enforces every module's documented examples
doctest:
	@echo "Running doctests..."
	@python -m unittest tests.test_doctests

## Measure true test coverage.
## Each test module runs in its own coverage process on purpose: a few
## stdlib-wrapping tests (trace/pdb/bdb) call ``sys.settrace`` and the atexit
## tests finalize coverage's own atexit hook. Either one silently disables
## tracing for every module that runs afterwards, so a single-process
## ``coverage run -m pytest`` reports a large false undercount (the per-module
## numbers collapse to ~10-30% even though isolated runs are 95%+). The
## per-file shards are combined before reporting source coverage; tests/ and
## tools/ are omitted because they are not shipped code.
coverage:
	@echo "Measuring coverage (per-file isolation)..."
	@rm -f .coverage .coverage.*
	@for f in tests/test_*.py; do \
		python -m coverage run --parallel-mode -m pytest -q "$$f" >/dev/null 2>&1 || true; \
	done
	@python -m coverage combine >/dev/null 2>&1 || true
	@python -m coverage report --omit='*/kilo-tmp/*,tests/*,tools/*'

## Run ruff to check code style and formatting
lint:
	@echo "Running linting..."
	@if python -m ruff --version >/dev/null 2>&1; then \
		python -m ruff check .; \
	else \
		echo "ruff not installed. Install with: make setup-dev"; \
		exit 1; \
	fi

## Run mypy for static type checking
typecheck:
	@echo "Running type checking..."
	@if python -m mypy --version >/dev/null 2>&1; then \
		python -m mypy . --exclude build --exclude dist; \
	else \
		echo "mypy not installed. Install with: make setup-dev"; \
		exit 1; \
	fi

## Run hello.py with an optional name argument (e.g., make run or make run NAME=Alice)
run:
	@echo "Running hello.py..."
	@python hello.py $(NAME)

## Invoke scaffold.sh to scaffold a new project
scaffold:
	@echo "Running scaffold.sh..."
	@./scaffold.sh

## Refresh the file copies embedded in scaffold.sh from the repository sources
refresh-scaffold:
	@echo "Refreshing the copies embedded in scaffold.sh..."
	@python tools/refresh_scaffold.py

## Run the bounded state-delta verification pass (foundation checks)
verify:
	@echo "Running state-delta verification..."
	@python tools/verify_state_delta.py

## Audit docstring ``Raises:`` clauses against the exceptions each function raises
audit-contracts:
	@echo "Auditing docstring Raises: clauses..."
	@python tools/audit_contracts.py --strict

## Install pre-commit hooks into .git/hooks
pre-commit-install:
	@echo "Installing pre-commit hooks..."
	@if command -v pre-commit >/dev/null 2>&1; then \
		pre-commit install; \
	else \
		echo "pre-commit not installed. Install with: pip install pre-commit"; \
		exit 1; \
	fi

## Run all pre-commit hooks against staged and tracked files
pre-commit-run:
	@echo "Running pre-commit hooks..."
	@if command -v pre-commit >/dev/null 2>&1; then \
		pre-commit run --all-files; \
	else \
		echo "pre-commit not installed. Install with: pip install pre-commit"; \
		exit 1; \
	fi

## Remove __pycache__, .pytest_cache, and other build artifacts
clean:
	@echo "Cleaning build artifacts..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type f -name ".coverage" -delete 2>/dev/null || true
	@find . -type f -name "coverage.xml" -delete 2>/dev/null || true

## Print usage information for all available targets
help:
	@echo "Available targets:"
	@echo "  test       Run the Python test suite (delta-aware; skips when clean/verified)"
	@echo "  test-full  Run the full test suite unconditionally"
	@echo "  doctest   Run the doctest suite that enforces documented examples"
	@echo "  coverage  Measure true test coverage (per-file isolation)"
	@echo "  setup-dev  Install the project with its development dependencies (ruff, mypy, pytest)"
	@echo "  lint      Run ruff code style checker"
	@echo "  typecheck  Run mypy static type checking"
	@echo "  run       Run hello.py (usage: make run [NAME=YourName])"
	@echo "  scaffold  Scaffold a new project using scaffold.sh"
	@echo "  refresh-scaffold  Refresh the copies embedded in scaffold.sh from the repository sources"
	@echo "  verify           Run the bounded state-delta verification pass (foundation checks)"
	@echo "  audit-contracts  Audit docstring Raises: clauses against actual raises"
	@echo "  clean            Remove build artifacts"
	@echo "  help       Show this help message"
	@echo "  pre-commit-install  Install pre-commit hooks into .git/hooks"
	@echo "  pre-commit-run     Run all pre-commit hooks against tracked files"