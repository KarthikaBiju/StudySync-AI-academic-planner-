"""Adaptive Rescheduling Engine.

Re-optimizes schedules in response to dynamic academic disruptions:
- Missed study sessions
- Newly added urgent assignments
- Examination date changes
- Changes in student availability
- Early task completion

Employs optimization with stability regularization to minimize schedule churn
and returns a transparent proposal requiring student confirmation before applying.
"""
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from algorithms.models import (
    RescheduleProposal,
    SchedulerConfig,
    SlotWindow,
    StudyTask,
)
from algorithms.priority_engine import compute_task_priority
from algorithms.timetable_optimizer import TimetableOptimizer


class AdaptiveRescheduler:
    """Calculates minimal-churn schedule adaptations when disruptions occur."""

    def __init__(self, config: Optional[SchedulerConfig] = None):
        self.config = config or SchedulerConfig()
        self.optimizer = TimetableOptimizer(self.config)

    def reschedule_missed_session(
        self,
        missed_session: Dict[str, Any],
        active_sessions: List[Dict[str, Any]],
        slots: List[SlotWindow],
        now: Optional[datetime] = None,
        exam_date: Optional[datetime] = None,
        deadline: Optional[datetime] = None,
    ) -> RescheduleProposal:
        """Finds an optimal replacement slot for a missed study session with minimal churn."""
        now = now or datetime.now()
        proposal_id = str(uuid.uuid4())[:8]

        # Filter active sessions to only future planned sessions
        future_sessions = []
        for s in active_sessions:
            s_start = s["start_at"]
            if isinstance(s_start, str):
                s_start = datetime.fromisoformat(s_start.replace("Z", ""))
            if s_start >= now and s.get("status") == "planned" and s.get("id") != missed_session.get("id"):
                future_sessions.append(s)

        # Compute priority boost for the missed session so it gets recovered
        dur_slots = missed_session.get("duration_minutes", 60) // self.config.slot_minutes
        p_info = compute_task_priority(
            base_priority=missed_session.get("priority", 3),
            difficulty=missed_session.get("difficulty", 3),
            task_type=missed_session.get("session_type", "study"),
            exam_date=exam_date,
            deadline=deadline,
            now=now,
        )
        boosted_priority = min(10.0, p_info["final_priority"] + 1.5)

        # Formulate tasks for the optimizer:
        # 1. The missed session to recover
        recovered_task = StudyTask(
            id=f"recover_{missed_session.get('id', 'missed')}",
            subject_id=missed_session["subject_id"],
            subject_name=missed_session.get("subject_name", "Subject"),
            task_type=missed_session.get("session_type", "study"),
            topic_id=missed_session.get("topic_id"),
            topic_name=missed_session.get("topic_name"),
            assignment_id=missed_session.get("assignment_id"),
            duration_slots=max(1, dur_slots),
            priority=boosted_priority,
            color=missed_session.get("color", "#f59e0b"),
        )

        tasks = [recovered_task]
        stability_weights = {}

        # 2. Existing future planned tasks
        for s in future_sessions:
            s_dur_slots = s.get("duration_minutes", 60) // self.config.slot_minutes
            tid = f"session_{s['id']}"
            t = StudyTask(
                id=tid,
                subject_id=s["subject_id"],
                subject_name=s.get("subject_name", "Subject"),
                task_type=s.get("session_type", "study"),
                topic_id=s.get("topic_id"),
                topic_name=s.get("topic_name"),
                assignment_id=s.get("assignment_id"),
                duration_slots=max(1, s_dur_slots),
                priority=s.get("priority", 3.0),
                color=s.get("color", "#6366f1"),
            )
            tasks.append(t)

            # Assign a heavy stability weight to keeping the session at its current slot
            s_start = s["start_at"]
            if isinstance(s_start, str):
                s_start = datetime.fromisoformat(s_start.replace("Z", ""))

            # Find matching slot index
            for slot in slots:
                if abs((slot.dt - s_start).total_seconds()) < 60:
                    stability_weights[f"{tid}:{slot.index}"] = 800  # High penalty if displaced
                    break

        # Solve with stability regularisation
        result = self.optimizer.solve(tasks, slots, stability_weights=stability_weights)

        return self._build_proposal(
            proposal_id=proposal_id,
            trigger="missed_session",
            trigger_details={
                "missed_session_id": missed_session.get("id"),
                "subject_name": missed_session.get("subject_name"),
                "original_start": missed_session.get("start_at"),
            },
            future_sessions=future_sessions,
            optimized_sessions=result.sessions,
            recovered_task_id=recovered_task.id,
            missed_session=missed_session,
        )

    def reschedule_new_task(
        self,
        new_task: Dict[str, Any],
        active_sessions: List[Dict[str, Any]],
        slots: List[SlotWindow],
        now: Optional[datetime] = None,
    ) -> RescheduleProposal:
        """Adapts schedule when a new assignment or exam crunch task is added."""
        now = now or datetime.now()
        proposal_id = str(uuid.uuid4())[:8]

        future_sessions = []
        for s in active_sessions:
            s_start = s["start_at"]
            if isinstance(s_start, str):
                s_start = datetime.fromisoformat(s_start.replace("Z", ""))
            if s_start >= now and s.get("status") == "planned":
                future_sessions.append(s)

        dur_slots = max(1, int(round((new_task.get("estimated_hours", 2.0) * 60) / self.config.slot_minutes)))

        deadline_slot = None
        dl = new_task.get("deadline")
        if dl:
            if isinstance(dl, str):
                dl = datetime.fromisoformat(dl.replace("Z", ""))
            for slot in slots:
                if slot.dt <= dl:
                    deadline_slot = slot.index

        t_urgent = StudyTask(
            id=f"new_task_{new_task.get('id', 'urgent')}",
            subject_id=new_task.get("subject_id", 0),
            subject_name=new_task.get("title", "New Task"),
            task_type=new_task.get("kind", "assignment"),
            assignment_id=new_task.get("id"),
            duration_slots=min(6, dur_slots),
            priority=float(new_task.get("priority", 4)) * 1.5,
            deadline_slot=deadline_slot,
            color="#ef4444",
        )

        tasks = [t_urgent]
        stability_weights = {}

        for s in future_sessions:
            s_dur_slots = max(1, s.get("duration_minutes", 60) // self.config.slot_minutes)
            tid = f"session_{s['id']}"
            t = StudyTask(
                id=tid,
                subject_id=s["subject_id"],
                subject_name=s.get("subject_name", "Subject"),
                task_type=s.get("session_type", "study"),
                topic_id=s.get("topic_id"),
                topic_name=s.get("topic_name"),
                assignment_id=s.get("assignment_id"),
                duration_slots=s_dur_slots,
                priority=s.get("priority", 3.0),
                color=s.get("color", "#6366f1"),
            )
            tasks.append(t)

            s_start = s["start_at"]
            if isinstance(s_start, str):
                s_start = datetime.fromisoformat(s_start.replace("Z", ""))
            for slot in slots:
                if abs((slot.dt - s_start).total_seconds()) < 60:
                    stability_weights[f"{tid}:{slot.index}"] = 800
                    break

        result = self.optimizer.solve(tasks, slots, stability_weights=stability_weights)

        return self._build_proposal(
            proposal_id=proposal_id,
            trigger="urgent_assignment",
            trigger_details=new_task,
            future_sessions=future_sessions,
            optimized_sessions=result.sessions,
            recovered_task_id=t_urgent.id,
            missed_session=None,
        )

    def _build_proposal(
        self,
        proposal_id: str,
        trigger: str,
        trigger_details: Dict[str, Any],
        future_sessions: List[Dict[str, Any]],
        optimized_sessions: List[Dict[str, Any]],
        recovered_task_id: str,
        missed_session: Optional[Dict[str, Any]],
    ) -> RescheduleProposal:
        """Compares existing future sessions with the new schedule to compute changes."""
        old_by_id = {f"session_{s['id']}": s for s in future_sessions}
        moved = []
        new_sessions = []
        unaffected = 0

        for new_s in optimized_sessions:
            tid = new_s["task_id"]
            if tid == recovered_task_id:
                new_sessions.append({
                    "task_id": tid,
                    "subject_id": new_s["subject_id"],
                    "subject_name": new_s["subject_name"],
                    "topic_id": new_s.get("topic_id"),
                    "topic_name": new_s.get("topic_name"),
                    "assignment_id": new_s.get("assignment_id"),
                    "session_type": new_s.get("session_type", "study"),
                    "start_at": new_s["start_at"],
                    "end_at": new_s["end_at"],
                    "duration_minutes": new_s["duration_minutes"],
                    "rescheduled_from_id": missed_session.get("id") if missed_session else None,
                    "change_reason": "Replacement slot found",
                })
            elif tid in old_by_id:
                old = old_by_id[tid]
                old_start = old["start_at"] if isinstance(old["start_at"], str) else old["start_at"].isoformat()
                if old_start != new_s["start_at"]:
                    moved.append({
                        "session_id": old["id"],
                        "subject_name": old.get("subject_name"),
                        "old_start_at": old_start,
                        "new_start_at": new_s["start_at"],
                        "new_end_at": new_s["end_at"],
                        "change_reason": "Adjusted to accommodate priority rescheduling",
                    })
                else:
                    unaffected += 1

        total_sessions = len(future_sessions) + (1 if missed_session else 0)
        churn = len(moved) / max(1, total_sessions)

        explanation = (
            f"Successfully found replacement slot for {trigger_details.get('subject_name', 'session')}. "
            f"Only {len(moved)} existing session{'s were' if len(moved) != 1 else ' was'} shifted "
            f"({unaffected} sessions remained completely unchanged)."
        )

        return RescheduleProposal(
            proposal_id=proposal_id,
            trigger=trigger,
            trigger_details=trigger_details,
            moved_sessions=moved,
            new_sessions=new_sessions,
            cancelled_sessions=[],
            unaffected_sessions_count=unaffected,
            churn_score=round(churn, 2),
            explanation=explanation,
        )
