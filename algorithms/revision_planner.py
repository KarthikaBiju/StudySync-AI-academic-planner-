"""Spaced Repetition Revision Planner using an enhanced SM-2 algorithm.

Maps student understanding ratings:
1: Very difficult
2: Difficult
3: Moderate
4: Good
5: Excellent

Computes next revision interval, ease factor update, and target dates.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, Any


UNDERSTANDING_LABELS = {
    1: "Very Difficult",
    2: "Difficult",
    3: "Moderate",
    4: "Good",
    5: "Excellent",
}


@dataclass
class RevisionPlanResult:
    understanding: int
    understanding_label: str
    repetitions: int
    ease_factor: float
    interval_days: int
    next_revision_at: datetime
    feedback: str


def compute_next_revision(
    understanding: int,
    current_repetitions: int = 0,
    current_ease_factor: float = 2.5,
    last_interval_days: int = 1,
    studied_at: datetime = None,
) -> RevisionPlanResult:
    """Calculates spaced repetition progression using the SM-2 algorithm.

    Args:
        understanding: 1 (Very difficult) to 5 (Excellent).
        current_repetitions: Count of successful consecutive reviews.
        current_ease_factor: Current difficulty multiplier (min 1.3).
        last_interval_days: Previous interval in days.
        studied_at: Timestamp of review (defaults to now).

    Returns:
        RevisionPlanResult with updated parameters and next revision date.
    """
    if studied_at is None:
        studied_at = datetime.now()

    q = max(1, min(5, int(understanding)))
    ef = max(1.3, float(current_ease_factor))
    reps = max(0, int(current_repetitions))

    if q < 3:
        # Failed or struggling: reset repetition count, schedule tomorrow
        reps = 0
        interval = 1
        # Ease factor decreases more sharply for poor performance
        ef = max(1.3, ef - 0.20)
        feedback = "Topic marked as challenging. Review scheduled for tomorrow to reinforce recall."
    else:
        # Successful recall
        if reps == 0:
            interval = 1
        elif reps == 1:
            interval = 6 if q >= 4 else 3
        else:
            interval = max(1, int(round(last_interval_days * ef)))

        reps += 1

        # Standard SM-2 formula for ease factor update:
        # EF' = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
        delta = 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)
        ef = max(1.3, round(ef + delta, 3))
        feedback = f"Great retention! Interval extended to {interval} day{'s' if interval > 1 else ''}."

    next_revision_at = studied_at + timedelta(days=interval)

    return RevisionPlanResult(
        understanding=q,
        understanding_label=UNDERSTANDING_LABELS.get(q, "Moderate"),
        repetitions=reps,
        ease_factor=ef,
        interval_days=interval,
        next_revision_at=next_revision_at,
        feedback=feedback,
    )
