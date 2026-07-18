"""Similarity scoring and feedback rules."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ScoreResult:
    score: int
    gap: Optional[float]
    level: str
    message: str
    color: str


def compare_angles(reference_angle: Optional[float], user_angle: Optional[float], joint_name: str, max_gap: float = 60.0) -> ScoreResult:
    if reference_angle is None and user_angle is None:
        return ScoreResult(0, None, "No Pose", "No human pose was detected in either the reference video or the camera feed.", "#FF3B30")
    if reference_angle is None:
        return ScoreResult(0, None, "No Reference", "No human pose was detected in the reference video. Try a clearer video.", "#FF3B30")
    if user_angle is None:
        return ScoreResult(0, None, "No Camera Pose", "No human pose was detected by the camera. Step back and keep the target joint visible.", "#FF3B30")

    gap = abs(reference_angle - user_angle)
    score = int(max(0, min(100, 100 - gap / max_gap * 100)))

    if score >= 90:
        return ScoreResult(score, gap, "Excellent", f"Your {joint_name} angle closely matches the reference. Keep it up.", "#34C759")
    if score >= 75:
        return ScoreResult(score, gap, "Good", f"Your {joint_name} angle is mostly correct. Difference: about {gap:.1f}°.", "#34C759")
    if score >= 55:
        direction = "too large" if user_angle > reference_angle else "too small"
        return ScoreResult(score, gap, "Adjust", f"Your {joint_name} angle is {direction} by about {gap:.1f}°. Slow down and align with the reference.", "#FF9500")

    direction = "too large" if user_angle > reference_angle else "too small"
    return ScoreResult(score, gap, "Mismatch", f"Your {joint_name} angle is {direction} by about {gap:.1f}°. Adjust your position and range of motion.", "#FF3B30")
