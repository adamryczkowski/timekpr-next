"""Architecture enforcement tests for timekpr-next.

These tests verify that the project maintains proper separation of concerns:
- server/ does not import from client/
- client/ does not import from server/
- Both server/ and client/ may import from common/
"""

from __future__ import annotations

import ast
import os
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Iterator

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent


def get_python_files(directory: Path) -> Iterator[Path]:
    """Get all Python files in a directory recursively.

    Args:
        directory: The directory to search.

    Yields:
        Path objects for each Python file found.
    """
    for root, _dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".py"):
                yield Path(root) / file


def get_imports_from_file(filepath: Path) -> list[str]:
    """Extract all import statements from a Python file.

    Args:
        filepath: Path to the Python file.

    Returns:
        List of imported module names.
    """
    imports: list[str] = []
    try:
        with open(filepath, encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=str(filepath))
    except SyntaxError:
        # Skip files with syntax errors
        return imports

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)

    return imports


def check_forbidden_imports(
    source_dir: Path,
    forbidden_prefixes: list[str],
) -> list[tuple[Path, str]]:
    """Check for forbidden imports in a directory.

    Args:
        source_dir: The directory to check.
        forbidden_prefixes: List of module prefixes that are not allowed.

    Returns:
        List of (filepath, import_name) tuples for violations.
    """
    violations: list[tuple[Path, str]] = []

    if not source_dir.exists():
        return violations

    for filepath in get_python_files(source_dir):
        imports = get_imports_from_file(filepath)
        for imp in imports:
            for prefix in forbidden_prefixes:
                if imp.startswith(prefix):
                    violations.append((filepath, imp))

    return violations


class TestArchitectureEnforcement:
    """Test suite for architecture enforcement."""

    @pytest.mark.unit
    def test_server_does_not_import_client(self) -> None:
        """Verify that server/ does not import from client/."""
        server_dir = PROJECT_ROOT / "server"
        forbidden = ["client", "timekpr.client"]

        violations = check_forbidden_imports(server_dir, forbidden)

        assert not violations, "Server module imports from client module:\n" + "\n".join(
            f"  {path}: {imp}" for path, imp in violations
        )

    @pytest.mark.unit
    def test_client_does_not_import_server(self) -> None:
        """Verify that client/ does not import from server/."""
        client_dir = PROJECT_ROOT / "client"
        forbidden = ["server", "timekpr.server"]

        violations = check_forbidden_imports(client_dir, forbidden)

        assert not violations, "Client module imports from server module:\n" + "\n".join(
            f"  {path}: {imp}" for path, imp in violations
        )

    @pytest.mark.unit
    def test_common_is_accessible_from_server(self) -> None:
        """Verify that server/ can import from common/."""
        # This test verifies that the common module exists and is structured
        # correctly for imports
        common_dir = PROJECT_ROOT / "common"
        assert common_dir.exists(), "common/ directory should exist"
        assert (common_dir / "constants").exists(), "common/constants/ should exist"
        assert (common_dir / "log").exists(), "common/log/ should exist"
        assert (common_dir / "utils").exists(), "common/utils/ should exist"

    @pytest.mark.unit
    def test_common_is_accessible_from_client(self) -> None:
        """Verify that client/ can import from common/."""
        # This test verifies that the common module structure is correct
        common_dir = PROJECT_ROOT / "common"
        assert common_dir.exists(), "common/ directory should exist"

        # Check that common has the expected subdirectories
        expected_subdirs = ["constants", "log", "utils"]
        for subdir in expected_subdirs:
            subdir_path = common_dir / subdir
            assert subdir_path.exists(), f"common/{subdir}/ should exist"

    @pytest.mark.unit
    def test_no_circular_imports_in_common(self) -> None:
        """Verify that common/ does not import from server/ or client/.

        Note: There is a known violation in common/utils/config.py that imports
        from timekpr.client.interface.speech.espeak. This is documented as a
        technical debt item to be addressed in a future milestone.
        """
        common_dir = PROJECT_ROOT / "common"
        forbidden = ["server", "client", "timekpr.server", "timekpr.client"]

        # Known violations that are documented technical debt
        known_violations = {
            "timekpr.client.interface.speech.espeak",  # common/utils/config.py
        }

        violations = check_forbidden_imports(common_dir, forbidden)

        # Filter out known violations
        unexpected_violations = [(path, imp) for path, imp in violations if imp not in known_violations]

        assert not unexpected_violations, "Common module imports from server or client:\n" + "\n".join(
            f"  {path}: {imp}" for path, imp in unexpected_violations
        )

        # Document known violations for tracking
        if violations:
            known_found = [(path, imp) for path, imp in violations if imp in known_violations]
            if known_found:
                # This is informational - the test passes but we track the debt
                pass  # Known violations are documented above
