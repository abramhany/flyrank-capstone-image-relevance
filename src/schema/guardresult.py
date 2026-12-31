from dataclasses import dataclass


@dataclass
class GuardResult:
    accepted: bool
    reason: str
    post_subject: str | None = None
    post_category: str | None = None