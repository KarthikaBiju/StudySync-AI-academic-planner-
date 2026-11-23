"""Services package for StudySync AI."""
try:
    from services.analytics_service import get_student_dashboard_analytics
    from services.reminder_service import run_reminder_checks
    from services.reschedule_service import (
        confirm_and_apply_proposal,
        detect_and_flag_missed_sessions,
        propose_missed_session_reschedule,
        propose_task_reschedule,
    )
    from services.timetable_service import generate_timetable_for_user
except ImportError:
    from backend.services.analytics_service import get_student_dashboard_analytics
    from backend.services.reminder_service import run_reminder_checks
    from backend.services.reschedule_service import (
        confirm_and_apply_proposal,
        detect_and_flag_missed_sessions,
        propose_missed_session_reschedule,
        propose_task_reschedule,
    )
    from backend.services.timetable_service import generate_timetable_for_user

__all__ = [
    "generate_timetable_for_user",
    "detect_and_flag_missed_sessions",
    "propose_missed_session_reschedule",
    "propose_task_reschedule",
    "confirm_and_apply_proposal",
    "run_reminder_checks",
    "get_student_dashboard_analytics",
]
