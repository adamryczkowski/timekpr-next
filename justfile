# Strict shell for all recipes

set shell := ["bash", "-euo", "pipefail", "-c"]

# Default help
[private]
help:
    just --list

# Ensure pipx is available (user-local, no sudo)
[private]
install-pipx:
    #!/usr/bin/env bash
    set -euo pipefail
    if command -v pipx >/dev/null 2>&1; then
      exit 0
    fi
    python3 -m pip install --user pipx
    python3 -m pipx ensurepath 2>/dev/null || pipx ensurepath || true

# Install a tool via pipx if not present
[private]
install-pipx-dependency name command_name="{{name}}": install-pipx
    #!/usr/bin/env bash
    set -euo pipefail
    if command -v {{ command_name }} >/dev/null 2>&1; then
      exit 0
    fi
    pipx install {{ name }}

# Install prek (pre-commit wrapper) if missing
[private]
install-prek: install-pipx
    #!/usr/bin/env bash
    set -euo pipefail
    if command -v prek >/dev/null 2>&1; then
      exit 0
    fi
    pipx install prek

# Install prek hooks into .git/hooks (ensures hooks are fetched)
install-hooks: install-prek
    #!/usr/bin/env bash
    set -euo pipefail
    prek install --install-hooks

# Setup development environment: install prek hooks
setup: install-hooks
    #!/usr/bin/env bash
    set -euo pipefail
    echo "Setup complete."

# Run formatting hooks (fixers that modify files)

# Shows a line before each formatter and reports only if files were modified.
format: install-prek
    #!/usr/bin/env bash
    set -euo pipefail

    # Helper function to run a formatter with clean output
    run_fmt() {
      local hook_id="$1"
      local extra_args="${2:-}"
      echo "Running $hook_id..."
      local output
      output=$(prek run "$hook_id" --all-files $extra_args 2>&1) || true
      # Check if hook exists
      if echo "$output" | grep -q "No hook with id"; then
        return 0
      fi
      # Show files that were modified
      if echo "$output" | grep -qE "(Fixing|Fixed|files were modified)"; then
        echo "$output" | grep -E "^Fixing" | head -20 || true
      fi
    }

    echo "==> Running formatting hooks"
    run_fmt end-of-file-fixer
    run_fmt trailing-whitespace
    run_fmt mixed-line-ending
    run_fmt ruff
    run_fmt ruff-format
    run_fmt yamlfix
    run_fmt shfmt
    run_fmt taplo-format
    run_fmt format-justfiles
    echo "==> Formatting complete"

# Run all prek hooks on all files (runs format first)

# Fails with non-zero exit code if any hook fails.
validate: format
    #!/usr/bin/env bash
    set -euo pipefail
    echo "==> Running all prek hooks"
    prek run --all-files

# Upgrade prek hooks to their latest versions

# Updates .pre-commit-config.yaml with newest hook versions (pinned to commit hashes)
upgrade-prek-dependencies: install-prek
    #!/usr/bin/env bash
    set -euo pipefail
    # Use --freeze to pin to commit hashes and avoid mutable tag warnings
    prek auto-update --freeze

# Alias for upgrade-prek-dependencies (legacy name)

alias update-prek := upgrade-prek-dependencies

# Backward-compatible alias for update-pre-commit (required by template hooks)

alias update-pre-commit := upgrade-prek-dependencies

# Clean temporary files
clean:
    #!/usr/bin/env bash
    set -euo pipefail
    find . -name "__pycache__" -type d -prune -exec rm -rf {} +
    find . -name "*.pyc" -type f -delete
    find . -name "*.pyo" -type f -delete
    rm -rf .ruff_cache/
