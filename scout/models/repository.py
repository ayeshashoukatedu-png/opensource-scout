"""Typed data structures for OpenSource Scout."""
from dataclasses import dataclass, field


@dataclass
class Issue:
    title: str
    url: str
    comments: int
    created_at: str
    label: str = "good first issue"


@dataclass
class Repository:
    full_name: str
    url: str
    description: str
    language: str
    stars: int
    open_issues: int
    pushed_at: str
    issues: list[Issue] = field(default_factory=list)

    @property
    def owner(self) -> str:
        return self.full_name.split("/")[0] if "/" in self.full_name else self.full_name

    @property
    def has_beginner_issues(self) -> bool:
        return len(self.issues) > 0


@dataclass
class ScoutResult:
    repo: Repository
    summary: str = ""