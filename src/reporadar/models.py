from dataclasses import dataclass


@dataclass(frozen=True)
class RepoEvent:
    repository: str = ""
    event_type: str = ""
    summary: str = ""
    identifier: str = ""
    files_changed: int = 0
    documentation_only: bool = False
    tests_only: bool = False
    code_touched: bool = False
    public_api_touched: bool = False
    security_sensitive: bool = False
    ci_or_release_touched: bool = False
    schema_touched: bool = False


@dataclass(frozen=True)
class RadarResult:
    identifier: str
    repository: str
    event_type: str
    change_summary: str
    risk: str
    architecture_impact: str
    recommended_action: str
    approval_needed: bool
