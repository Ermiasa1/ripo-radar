from __future__ import annotations

from dataclasses import dataclass


SECURITY_KEYWORDS = (
    "auth",
    "security",
    "secret",
    "token",
    "password",
    "oauth",
    "jwt",
    "crypto",
    "encrypt",
    "login",
)

CI_RELEASE_KEYWORDS = (
    ".github/workflows",
    ".github/",
    "ci",
    "release",
    "tox.ini",
    "noxfile",
    "pyproject.toml",
    "setup.py",
)

SCHEMA_KEYWORDS = (
    "migrations",
    "migration",
    "schema",
    "alembic",
    "sql",
    "prisma",
    "database",
    "db/",
)

DOC_PREFIXES = ("docs/", "doc/", "examples/", "example/")
DOC_SUFFIXES = (".md", ".rst", ".txt")
TEST_PREFIXES = ("tests/", "test/")
CODE_PREFIXES = ("src/", "lib/", "flask/", "app/")
PUBLIC_API_PREFIXES = ("src/flask/", "flask/", "src/api/", "lib/api/", "src/public/", "lib/public/")
CODE_SUFFIXES = (".py", ".pyi", ".js", ".ts", ".tsx", ".c", ".cpp", ".go", ".rs")


@dataclass(frozen=True)
class ChangeSignals:
    documentation_only: bool
    tests_only: bool
    code_touched: bool
    public_api_touched: bool
    security_sensitive: bool
    ci_or_release_touched: bool
    schema_touched: bool


def infer_change_signals(files: list[str], message: str, body: str = "") -> ChangeSignals:
    normalized = [path.replace("\\", "/") for path in files]
    joined = " ".join([message, body, *normalized]).lower()

    documentation_only = bool(normalized) and all(_is_docs(path) for path in normalized)
    tests_only = bool(normalized) and all(_is_tests(path) for path in normalized)
    code_touched = any(_is_code(path) for path in normalized)
    ci_or_release_touched = any(keyword in joined for keyword in CI_RELEASE_KEYWORDS)
    schema_touched = any(keyword in joined for keyword in SCHEMA_KEYWORDS)

    public_api_touched = code_touched and (
        _has_public_api_path(normalized) or _has_public_api_text(message, body)
    )
    security_sensitive = code_touched and any(keyword in joined for keyword in SECURITY_KEYWORDS)

    return ChangeSignals(
        documentation_only=documentation_only,
        tests_only=tests_only,
        code_touched=code_touched,
        public_api_touched=public_api_touched,
        security_sensitive=security_sensitive,
        ci_or_release_touched=ci_or_release_touched,
        schema_touched=schema_touched,
    )


def _is_docs(path: str) -> bool:
    lowered = path.lower()
    return lowered.startswith(DOC_PREFIXES) or lowered.endswith(DOC_SUFFIXES)


def _is_tests(path: str) -> bool:
    lowered = path.lower()
    return lowered.startswith(TEST_PREFIXES)


def _is_code(path: str) -> bool:
    lowered = path.lower()
    return lowered.startswith(CODE_PREFIXES) or lowered.endswith(CODE_SUFFIXES)


def _has_public_api_path(files: list[str]) -> bool:
    for path in files:
        lowered = path.lower()
        if lowered.endswith("__init__.py"):
            return True
        if lowered.startswith(PUBLIC_API_PREFIXES):
            return True
    return False


def _has_public_api_text(message: str, body: str) -> bool:
    joined = f"{message} {body}".lower()
    return "public api" in joined or "export" in joined or "interface" in joined
