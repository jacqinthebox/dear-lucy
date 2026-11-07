.PHONY: fmt lint test test-anon links sync-agents check-sync pre-commit

# Fix formatting issues (trailing whitespace, end of file)
fmt:
	pre-commit run trailing-whitespace --all-files || true
	pre-commit run end-of-file-fixer --all-files || true

# Run all pre-commit hooks
lint:
	pre-commit run --all-files

test:
	bash tests/setup.sh

# Proxy tests. Needs the venv from anon/README.md; separate from `test`
# because Presidio and spaCy are large.
test-anon:
	cd anon && python -m pytest -q

# Check all markdown links (Sources tables must stay live)
links:
	lychee --no-progress '**/*.md'

# Regenerate the cross-agent rule files from blocking-rules.md
sync-agents:
	./sync-agents.sh

# Fail if a generated agent file was edited by hand.
# Regenerates, then compares against what was there before.
GENERATED = GEMINI.md .github/copilot-instructions.md .github/instructions/*.instructions.md \
	agents/claude/*.md agents/opencode/*.md agents/copilot/*.md

check-sync:
	@before=$$(cat $(GENERATED) | shasum); \
	./sync-agents.sh >/dev/null; \
	after=$$(cat $(GENERATED) | shasum); \
	if [ "$$before" != "$$after" ]; then \
		echo "Generated agent files were edited by hand and have been regenerated."; \
		echo "Put rule changes in dear-lucy-core-principles/references/blocking-rules.md"; \
		echo "and agent changes in agents/source/, then re-stage."; \
		exit 1; \
	fi; \
	echo "Agent files in sync"

# Alias for lint
pre-commit: lint
