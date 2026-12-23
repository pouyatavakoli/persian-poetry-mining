.PHONY: help install lint test check audit audit-sample

PYTHON ?= python3
BIN := .venv/bin

help:  ## Show the available commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

install:  ## Create .venv and install the project with its development tools
	$(PYTHON) -m venv .venv
	$(BIN)/pip install -e ".[dev]"

lint:  ## Check the code style
	$(BIN)/ruff check .

test:  ## Run the tests
	$(BIN)/pytest

check: lint test  ## Run everything a pull request must pass

audit:  ## Run the full data audit (10 to 16 minutes)
	$(BIN)/ganjoor-audit

audit-sample:  ## Run the audit on 1,000 poems, in a separate folder
	$(BIN)/ganjoor-audit --sample 1000
