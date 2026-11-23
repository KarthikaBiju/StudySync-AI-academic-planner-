"""Algorithms package for StudySync AI."""
from algorithms.adaptive_scheduler import AdaptiveRescheduler
from algorithms.evaluation import compare_schedulers, evaluate_schedule
from algorithms.models import (
    RescheduleProposal,
    ScheduleOutput,
    SchedulerConfig,
    SlotWindow,
    StudyTask,
)
from algorithms.priority_engine import compute_task_priority
from algorithms.recommendations import RecommendationEngine
from algorithms.revision_planner import compute_next_revision
from algorithms.timetable_optimizer import TimetableOptimizer, generate_time_slots

__all__ = [
    "StudyTask",
    "SlotWindow",
    "SchedulerConfig",
    "ScheduleOutput",
    "RescheduleProposal",
    "TimetableOptimizer",
    "AdaptiveRescheduler",
    "generate_time_slots",
    "compute_task_priority",
    "compute_next_revision",
    "RecommendationEngine",
    "evaluate_schedule",
    "compare_schedulers",
]
