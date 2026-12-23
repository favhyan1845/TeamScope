import ast
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent.parent / "app"


def _collect_imports(directory: Path) -> list[tuple[Path, str]]:
    found: list[tuple[Path, str]] = []
    for py_file in directory.rglob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    found.append((py_file, alias.name))
            elif isinstance(node, ast.ImportFrom) and node.module:
                found.append((py_file, node.module))
    return found


def test_domain_layer_has_zero_framework_or_outer_layer_imports() -> None:
    forbidden_prefixes = (
        "fastapi",
        "pydantic",
        "motor",
        "pymongo",
        "httpx",
        "apscheduler",
        "app.application",
        "app.infrastructure",
        "app.interfaces",
        "app.core",
    )
    violations = [
        f"{path.relative_to(APP_ROOT)} imports {module}"
        for path, module in _collect_imports(APP_ROOT / "domain")
        if any(module == p or module.startswith(f"{p}.") for p in forbidden_prefixes)
    ]
    assert violations == [], f"Domain layer violations: {violations}"


def test_application_layer_does_not_import_infrastructure_or_interfaces() -> None:
    forbidden_prefixes = (
        "fastapi",
        "motor",
        "pymongo",
        "httpx",
        "apscheduler",
        "app.infrastructure",
        "app.interfaces",
        "app.core",
    )
    violations = [
        f"{path.relative_to(APP_ROOT)} imports {module}"
        for path, module in _collect_imports(APP_ROOT / "application")
        if any(module == p or module.startswith(f"{p}.") for p in forbidden_prefixes)
    ]
    assert violations == [], f"Application layer violations: {violations}"
