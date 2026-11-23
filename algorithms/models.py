"""Data transfer objects and models for the pure Python algorithms.
No dependencies on Flask or SQLAlchemy, allowing direct usage in unit tests and experiments.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class StudyTask:
    """A unit of work that needs to be scheduled."""
    id: str
    subject_id: int
    subject_name: str
    task_type: str = "study"  # "study", "revision", "assignment"
    topic_id: Optional[int] = None
    topic_name: Optional[str] = None
    assignment_id: Optional[int] = None
    duration_slots: int = 2  # 30-min slots (default 1 hr)
    difficulty: int = 3      # 1 easy .. 5 hard
    priority: float = 3.0    # 1 low .. 5 high
    deadline_slot: Optional[int] = None  # Latest slot index before deadline
    earliest_slot: int = 0
    pinned_slot: Optional[int] = None    # If session is already committed/fixed
    target_weekly_hours: Optional[float] = None
    color: str = "#6366f1"


@dataclass
class SlotWindow:
    """A discrete time window (typically 30 minutes)."""
    index: int
    day_index: int       # Day offset from week_start (0..6)
    minute_of_day: int   # 0 to 1439
    dt: datetime
    is_available: bool = True
    unavailability_reason: Optional[str] = None
    preference_weight: float = 1.0  # 1.0 preferred, 0.5 outside preferred window


@dataclass
class SchedulerConfig:
    """User preferences and scheduler tuning parameters."""
    slot_minutes: int = 30
    preferred_start_minute: int = 9 * 60   # 09:00
    preferred_end_minute: int = 21 * 60   # 21:00
    daily_max_slots: int = 12             # 6 hours
    break_slots: int = 1                  # 1 slot break after study
    min_session_slots: int = 1            # 30 mins
    max_session_slots: int = 4            # 2 hours
    solver_timeout_seconds: float = 10.0


@dataclass
class ScheduledSlot:
    """An assigned task in a specific slot."""
    slot_index: int
    start_time: datetime
    end_time: datetime
    task: StudyTask


@dataclass
class ScheduleOutput:
    """Result of running the timetable optimizer."""
    status: str  # "OPTIMAL", "FEASIBLE", "INFEASIBLE"
    objective_value: float
    sessions: List[Dict[str, Any]]
    infeasibility_reasons: List[str] = field(default_factory=list)
    daily_slot_counts: Dict[int, int] = field(default_factory=dict)
    feasibility_rate: float = 1.0
    deadline_satisfaction: float = 1.0
    workload_balance_std: float = 0.0


@dataclass
class RescheduleProposal:
    """Proposed schedule adjustment for user review and confirmation."""
    proposal_id: str
    trigger: str  # "missed_session", "urgent_assignment", "availability_change", "early_completion"
    trigger_details: Dict[str, Any]
    moved_sessions: List[Dict[str, Any]]
    new_sessions: List[Dict[str, Any]]
    cancelled_sessions: List[Dict[str, Any]]
    unaffected_sessions_count: int
    churn_score: float
    explanation: str
