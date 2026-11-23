"""Validation specs shared by routes."""
from utils.validation import (
    parse, v_bool, v_choice, v_date, v_datetime, v_float, v_int, v_optional, v_str, v_time
)
from utils.errors import ApiError

PROFILE_SPEC = {
    "name": (v_str(1, 120), True),
    "institution": (v_optional(v_str(1, 160)), False),
    "course": (v_optional(v_str(1, 160)), False),
    "semester": (v_optional(v_int(1, 12)), False),
    "academic_goals": (v_optional(v_str(0, 2000)), False),
    "daily_study_hours": (v_float(0.5, 16), False),
    "preferred_start_time": (v_time, False),
    "preferred_end_time": (v_time, False),
    "session_minutes": (v_int(15, 240), False),
    "min_session_minutes": (v_int(15, 240), False),
    "max_session_minutes": (v_int(15, 360), False),
    "break_minutes": (v_int(0, 60), False),
}

PREFERENCE_SPEC = {
    "theme": (v_choice("light", "dark", "system"), False),
    "notifications_enabled": (v_bool, False),
    "browser_notifications": (v_bool, False),
    "reminder_lead_minutes": (v_int(0, 240), False),
    "weekly_summary": (v_bool, False),
}

SUBJECT_SPEC = {
    "name": (v_str(1, 120), True),
    "difficulty": (v_int(1, 5), False),
    "priority": (v_int(1, 5), False),
    "color": (v_optional(v_str(4, 9)), False),
    "target_weekly_hours": (v_optional(v_float(0, 80)), False),
    "is_archived": (v_bool, False),
}

TOPIC_SPEC = {
    "name": (v_str(1, 160), True),
    "estimated_hours": (v_float(0.25, 100), False),
    "status": (v_choice("not_started", "in_progress", "completed"), False),
}

AVAILABILITY_SPEC = {
    "day_of_week": (v_int(0, 6), True),  # Monday = 0
    "start_time": (v_time, True),
    "end_time": (v_time, True),
    "kind": (v_choice("college", "personal", "unavailable"), False),
    "label": (v_optional(v_str(1, 120)), False),
}

ASSIGNMENT_SPEC = {
    "title": (v_str(1, 200), True),
    "subject_id": (v_optional(v_int(1, 1000000000)), False),
    "description": (v_optional(v_str(0, 5000)), False),
    "kind": (v_choice("assignment", "project", "presentation", "other"), False),
    "deadline": (v_datetime, True),
    "estimated_hours": (v_float(0.25, 100), False),
    "priority": (v_int(1, 5), False),
    "status": (v_choice("pending", "in_progress", "completed"), False),
}

EXAMINATION_SPEC = {
    "title": (v_str(1, 200), True),
    "subject_id": (v_int(1, 1000000000), True),
    "exam_type": (v_choice("internal", "semester", "practical"), False),
    "exam_date": (v_datetime, True),
    "duration_minutes": (v_int(15, 600), False),
}

TIMETABLE_GENERATE_SPEC = {
    "name": (v_optional(v_str(1, 120)), False),
    "week_start": (v_optional(v_date), False),
    "days_ahead": (v_optional(v_int(1, 28)), False),
    "include_revisions": (v_optional(v_bool), False),
    "include_assignments": (v_optional(v_bool), False),
    "enforce_breaks": (v_optional(v_bool), False),
    "max_daily_hours": (v_optional(v_float(1, 16)), False),
}

SESSION_UPDATE_SPEC = {
    "status": (v_choice("planned", "completed", "missed", "rescheduled", "cancelled"), False),
    "start_at": (v_optional(v_datetime), False),
    "end_at": (v_optional(v_datetime), False),
    "topic_id": (v_optional(v_int(1, 1000000000)), False),
}

REVISION_SPEC = {
    "topic_id": (v_int(1, 1000000000), True),
    "understanding": (v_int(1, 5), True),  # 1 very difficult .. 5 excellent
    "studied_at": (v_optional(v_datetime), False),
}

GOAL_SPEC = {
    "goal_type": (v_choice("daily_hours", "weekly_hours", "subject_hours", "revision_count"), True),
    "target_value": (v_float(0.1, 1000), True),
    "subject_id": (v_optional(v_int(1, 1000000000)), False),
    "is_active": (v_optional(v_bool), False),
}

STUDY_LOG_SPEC = {
    "subject_id": (v_int(1, 1000000000), True),
    "session_id": (v_optional(v_int(1, 1000000000)), False),
    "started_at": (v_datetime, True),
    "minutes": (v_int(1, 1440), True),
    "notes": (v_optional(v_str(0, 5000)), False),
}


def check_profile_consistency(merged):
    """Cross-field rules on the merged (existing + incoming) profile values."""
    from datetime import time
    errors = {}
    st = merged.get("preferred_start_time") or time(9, 0)
    et = merged.get("preferred_end_time") or time(21, 0)
    if st >= et:
        errors["preferred_end_time"] = "must be after preferred_start_time"
    min_s = merged.get("min_session_minutes") or 30
    sess = merged.get("session_minutes") or 60
    max_s = merged.get("max_session_minutes") or 120
    if not (min_s <= sess <= max_s):
        errors["session_minutes"] = "must satisfy min_session_minutes <= session_minutes <= max_session_minutes"
    if errors:
        raise ApiError("Validation failed", 422, errors)


PROFILE_CONSISTENCY_FIELDS = (
    "preferred_start_time", "preferred_end_time", "session_minutes",
    "min_session_minutes", "max_session_minutes"
)
