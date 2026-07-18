"""Tiny session statistics helper."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class SessionStats:
    scores: List[int] = field(default_factory=list)

    def add(self, score: int) -> None:
        self.scores.append(score)
        if len(self.scores) > 1000:
            self.scores = self.scores[-1000:]

    @property
    def average(self) -> int:
        if not self.scores:
            return 0
        return int(sum(self.scores) / len(self.scores))

    @property
    def best(self) -> int:
        return max(self.scores) if self.scores else 0

    @property
    def frames(self) -> int:
        return len(self.scores)

    def reset(self) -> None:
        self.scores.clear()
