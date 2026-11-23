"""Priority Engine: Multi-factor dynamic academic priority calculation.

Transparent, explainable calculation combining:
1. Base subject priority (1..5)
2. Subject difficulty weight (1..5)
3. Upcoming examination proximity (urgency boost)
4. Assignment deadlines and overdue penalties
5. Spaced repetition urgency (days overdue for revision)
6. Subject neglect / workload deficit
"""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def calculate_exam_urgency_factor(exam_date: Optional[datetime], now: Optional[datetime] = None) -> float:
    """Computes urgency multiplier based on proximity to an exam."""
    if exam_date is None:
        return 1.0
    now = now or datetime.now()
    delta_days = (exam_date - now).total_seconds() / 86400.0

    if delta_days <= 0:
        return 2.5  # Exam is today or immediate
    elif delta_days <= 2:
        return 2.4
    elif delta_days <= 5:
        return 2.0
    elif delta_days <= 10:
        return 1.6
    elif delta_days <= 21:
        return 1.3
    else:
        return 1.05


def calculate_assignment_urgency_factor(deadline: Optional[datetime], now: Optional[datetime] = None) -> float:
    """Computes urgency multiplier based on assignment deadline."""
    if deadline is None:
        return 1.0
    now = now or datetime.now()
    delta_hours = (deadline - now).total_seconds() / 3600.0

    if delta_hours <= 0:
        return 3.0  # Overdue task
    elif delta_hours <= 24:
        return 2.5
    elif delta_hours <= 48:
        return 2.0
    elif delta_hours <= 96:
        return 1.5
    elif delta_hours <= 168:
        return 1.25
    else:
        return 1.0


def calculate_revision_urgency_factor(next_revision_at: Optional[datetime], now: Optional[datetime] = None) -> float:
    """Computes urgency factor based on spaced repetition schedule."""
    if next_revision_at is None:
        return 1.0
    now = now or datetime.now()
    delta_days = (now - next_revision_at).total_seconds() / 86400.0
    if delta_days >= 3:
        return 2.2  # Significantly overdue
    elif delta_days >= 0:
        return 1.8  # Due now
    elif delta_days >= -1:
        return 1.3  # Due tomorrow
    else:
        return 0.9


def compute_task_priority(
    base_priority: int = 3,
    difficulty: int = 3,
    task_type: str = "study",
    exam_date: Optional[datetime] = None,
    deadline: Optional[datetime] = None,
    next_revision_at: Optional[datetime] = None,
    target_hours: Optional[float] = None,
    studied_hours_this_week: float = 0.0,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Computes an explainable aggregate priority score in [1.0, 10.0].

    Returns a breakdown of components so students can understand why a session is scheduled.
    """
    now = now or datetime.now()

    # 1. Base components normalized to 1.0 .. 5.0
    bp = max(1.0, min(5.0, float(base_priority)))
    diff = max(1.0, min(5.0, float(difficulty)))

    # Weighted core (difficulty slightly weighted to ensure hard subjects get attention)
    core_score = 0.55 * bp + 0.45 * diff

    # 2. Multipliers
    exam_mult = calculate_exam_urgency_factor(exam_date, now)
    assign_mult = calculate_assignment_urgency_factor(deadline, now) if task_type == "assignment" else 1.0
    rev_mult = calculate_revision_urgency_factor(next_revision_at, now) if task_type == "revision" else 1.0

    urgency_multiplier = max(exam_mult, assign_mult, rev_mult)

    # 3. Deficit factor (if target hours exist and student is behind)
    deficit_multiplier = 1.0
    if target_hours and target_hours > 0:
        ratio = studied_hours_this_week / target_hours
        if ratio < 0.5:
            deficit_multiplier = 1.3
        elif ratio < 0.8:
            deficit_multiplier = 1.15

    # Aggregate final priority scaled to 1.0 - 10.0
    raw = core_score * urgency_multiplier * deficit_multiplier
    final_score = round(max(1.0, min(10.0, raw)), 2)

    return {
        "final_priority": final_score,
        "base_priority": bp,
        "difficulty": diff,
        "exam_multiplier": exam_mult,
        "assignment_multiplier": assign_mult,
        "revision_multiplier": rev_mult,
        "deficit_multiplier": deficit_multiplier,
        "explanation": (
            f"Base: {core_score:.1f} | Urgency factor: {urgency_multiplier:.2f} "
            f"({'Exam near' if exam_mult > 1.2 else 'Deadline near' if assign_mult > 1.2 else 'Standard'})"
        ),
    }
