"""Intelligent Timetable Generator using Google OR-Tools CP-SAT.

Formulates weekly academic scheduling as an exact Constraint Satisfaction and
Optimization Problem (COP) respecting all hard constraints and optimizing:
1. Academic priority & urgency (exams, deadlines, difficulty)
2. Daily workload distribution & balance
3. Student study time preferences
4. Required breaks and consecutive session bounds
"""
import logging
from datetime import date, datetime, time, timedelta
from typing import Any, Dict, List, Optional, Tuple

try:
    from ortools.sat.python import cp_model
    ORTOOLS_AVAILABLE = True
except ImportError:
    ORTOOLS_AVAILABLE = False

from algorithms.models import (
    ScheduleOutput,
    SchedulerConfig,
    SlotWindow,
    StudyTask,
)

log = logging.getLogger("studysync.optimizer")


def generate_time_slots(
    week_start: date,
    days_ahead: int = 7,
    slot_minutes: int = 30,
    unavailable_windows: Optional[List[Dict[str, Any]]] = None,
    preferred_start: time = time(9, 0),
    preferred_end: time = time(21, 0),
) -> List[SlotWindow]:
    """Generates discrete time slots over the scheduling horizon and marks availability."""
    slots = []
    slots_per_day = (24 * 60) // slot_minutes
    unavail = unavailable_windows or []

    for d in range(days_ahead):
        curr_date = week_start + timedelta(days=d)
        weekday = curr_date.weekday()  # Monday = 0, Sunday = 6

        # Filter unavailable blocks for this weekday
        day_unavail = [u for u in unavail if u.get("day_of_week") == weekday]

        for s in range(slots_per_day):
            min_of_day = s * slot_minutes
            h = min_of_day // 60
            m = min_of_day % 60
            slot_time = time(h, m)
            slot_dt = datetime.combine(curr_date, slot_time)

            # Check sleep / unearthly hours (e.g. 00:00 to 07:00 sleep by default)
            is_available = True
            unavail_reason = None
            if min_of_day < 7 * 60 or min_of_day >= 23 * 60:
                is_available = False
                unavail_reason = "Rest / Night hours"

            # Check explicit availability blocks from database
            if is_available:
                for block in day_unavail:
                    b_start = block["start_time"]
                    b_end = block["end_time"]
                    if isinstance(b_start, str):
                        b_start = datetime.strptime(b_start, "%H:%M").time()
                    if isinstance(b_end, str):
                        b_end = datetime.strptime(b_end, "%H:%M").time()

                    if b_start <= slot_time < b_end:
                        is_available = False
                        unavail_reason = block.get("label") or block.get("kind", "Unavailable")
                        break

            # Preference weight: 1.0 inside preferred hours, 0.5 outside
            pref_weight = 1.0
            if preferred_start <= slot_time < preferred_end:
                pref_weight = 1.2
            else:
                pref_weight = 0.6

            slot_idx = d * slots_per_day + s
            slots.append(
                SlotWindow(
                    index=slot_idx,
                    day_index=d,
                    minute_of_day=min_of_day,
                    dt=slot_dt,
                    is_available=is_available,
                    unavailability_reason=unavail_reason,
                    preference_weight=pref_weight,
                )
            )

    return slots


class TimetableOptimizer:
    """CP-SAT formulation for generating balanced, constraint-compliant student timetables."""

    def __init__(self, config: Optional[SchedulerConfig] = None):
        self.config = config or SchedulerConfig()

    def solve(
        self,
        tasks: List[StudyTask],
        slots: List[SlotWindow],
        pinned_sessions: Optional[List[Dict[str, Any]]] = None,
        stability_weights: Optional[Dict[str, int]] = None,
    ) -> ScheduleOutput:
        """Solves the timetable scheduling problem.

        Args:
            tasks: List of academic tasks to be scheduled.
            slots: Ordered list of discrete slot windows.
            pinned_sessions: Existing sessions that must not be moved.
            stability_weights: Task-slot bonus weights for adaptive rescheduling.
        """
        if not tasks:
            return ScheduleOutput(
                status="FEASIBLE",
                objective_value=0.0,
                sessions=[],
                infeasibility_reasons=["No tasks provided to schedule."],
            )

        if not ORTOOLS_AVAILABLE:
            log.warning("OR-Tools not available; falling back to heuristic solver.")
            return self._solve_heuristic(tasks, slots, pinned_sessions)

        model = cp_model.CpModel()
        num_tasks = len(tasks)
        num_slots = len(slots)
        slots_per_day = (24 * 60) // self.config.slot_minutes
        num_days = max(1, num_slots // slots_per_day)

        # -------------------------------------------------------------
        # Decision Variables:
        # start_vars[(i, t)] == 1 if task i starts at slot t
        # assign_vars[(i, t)] == 1 if task i occupies slot t
        # -------------------------------------------------------------
        start_vars: Dict[Tuple[int, int], cp_model.IntVar] = {}
        assign_vars: Dict[Tuple[int, int], cp_model.IntVar] = {}
        is_scheduled: Dict[int, cp_model.IntVar] = {}

        for i, task in enumerate(tasks):
            is_scheduled[i] = model.NewBoolVar(f"is_sched_t{i}")
            dur = task.duration_slots

            for t, slot in enumerate(slots):
                assign_vars[(i, t)] = model.NewBoolVar(f"assign_t{i}_s{t}")

                # Check if task can start at slot t
                can_start = True
                if t + dur > num_slots:
                    can_start = False
                elif slot.day_index != slots[min(num_slots - 1, t + dur - 1)].day_index:
                    # Sessions must not cross midnight
                    can_start = False
                elif any(not slots[t + k].is_available for k in range(dur)):
                    can_start = False
                elif task.deadline_slot is not None and (t + dur - 1) > task.deadline_slot:
                    can_start = False
                elif t < task.earliest_slot:
                    can_start = False

                if can_start:
                    start_vars[(i, t)] = model.NewBoolVar(f"start_t{i}_s{t}")
                else:
                    # Fix to 0
                    start_vars[(i, t)] = model.NewConstant(0)

        # -------------------------------------------------------------
        # Constraint 1: Single Start per Task & Duration Linking
        # -------------------------------------------------------------
        for i, task in enumerate(tasks):
            dur = task.duration_slots
            starts_for_task = [start_vars[(i, t)] for t in range(num_slots)]
            model.Add(sum(starts_for_task) == is_scheduled[i])

            # Link assign_vars with start_vars
            for t in range(num_slots):
                # Slot t is occupied by task i if it started in [t - dur + 1 .. t]
                relevant_starts = [
                    start_vars[(i, prev_t)]
                    for prev_t in range(max(0, t - dur + 1), t + 1)
                    if (i, prev_t) in start_vars
                ]
                if relevant_starts:
                    model.Add(assign_vars[(i, t)] == sum(relevant_starts))
                else:
                    model.Add(assign_vars[(i, t)] == 0)

        # -------------------------------------------------------------
        # Constraint 2: No Overlap & Unavailable Slots
        # -------------------------------------------------------------
        for t in range(num_slots):
            # At most one task in any slot
            model.Add(sum(assign_vars[(i, t)] for i in range(num_tasks)) <= 1)

            # Hard constraint: unavailable slots cannot be used
            if not slots[t].is_available:
                for i in range(num_tasks):
                    model.Add(assign_vars[(i, t)] == 0)

        # -------------------------------------------------------------
        # Constraint 3: Pinned Sessions
        # -------------------------------------------------------------
        if pinned_sessions:
            for pinned in pinned_sessions:
                t_idx = pinned.get("slot_index")
                task_id = pinned.get("task_id")
                if t_idx is not None and 0 <= t_idx < num_slots:
                    for i, task in enumerate(tasks):
                        if task.id == task_id:
                            model.Add(start_vars[(i, t_idx)] == 1)
                            model.Add(is_scheduled[i] == 1)

        # -------------------------------------------------------------
        # Constraint 4: Daily Workload Cap
        # -------------------------------------------------------------
        daily_task_slots: Dict[int, List[cp_model.IntVar]] = {d: [] for d in range(num_days)}
        for t, slot in enumerate(slots):
            d = slot.day_index
            for i in range(num_tasks):
                daily_task_slots[d].append(assign_vars[(i, t)])

        for d in range(num_days):
            model.Add(sum(daily_task_slots[d]) <= self.config.daily_max_slots)

        # -------------------------------------------------------------
        # Constraint 5: Sufficient Breaks
        # After a study session completes, enforce break_slots if required
        # -------------------------------------------------------------
        break_slots = self.config.break_slots
        if break_slots > 0:
            for t in range(num_slots - break_slots):
                for i in range(num_tasks):
                    dur = tasks[i].duration_slots
                    end_slot = t + dur
                    if end_slot < num_slots and slots[t].day_index == slots[end_slot].day_index:
                        # If task i started at t, slots in [end_slot .. end_slot + break_slots - 1] cannot start any task
                        for b in range(break_slots):
                            b_slot = end_slot + b
                            if b_slot < num_slots:
                                for j in range(num_tasks):
                                    model.AddImplication(start_vars[(i, t)], start_vars[(j, b_slot)].Not())

        # -------------------------------------------------------------
        # Objective Function:
        # Maximize:
        # + Priority & Urgency weight for scheduled tasks
        # + Preference for preferred study hours
        # + Stability weight (for adaptive rescheduling)
        # - Workload imbalance penalty
        # - Tardiness / late placement
        # -------------------------------------------------------------
        objective_terms = []

        # 1. Base scheduling rewards
        for i, task in enumerate(tasks):
            # Scale priority to integer weight
            p_weight = int(round(task.priority * 100))
            objective_terms.append(is_scheduled[i] * p_weight * 10)

            for t, slot in enumerate(slots):
                pref_score = int(round(slot.preference_weight * 20))
                # Encourage earlier scheduling for urgent tasks
                urgency_bias = max(1, int(100 - (t * 50 // max(1, num_slots))))
                objective_terms.append(start_vars[(i, t)] * (pref_score + urgency_bias))

                # Stability bonus if adaptive rescheduling provided a prior slot
                if stability_weights and f"{task.id}:{t}" in stability_weights:
                    objective_terms.append(start_vars[(i, t)] * stability_weights[f"{task.id}:{t}"])

        # 2. Daily workload balance (penalize extreme variance)
        avg_slots = sum(t.duration_slots for t in tasks) // max(1, num_days)
        for d in range(num_days):
            day_sum = sum(daily_task_slots[d])
            dev = model.NewIntVar(-self.config.daily_max_slots, self.config.daily_max_slots, f"dev_d{d}")
            model.Add(dev == day_sum - avg_slots)
            abs_dev = model.NewIntVar(0, self.config.daily_max_slots, f"abs_dev_d{d}")
            model.AddAbsEquality(abs_dev, dev)
            objective_terms.append(abs_dev * -15)

        model.Maximize(sum(objective_terms))

        # Solve model
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = self.config.solver_timeout_seconds
        solver.parameters.num_search_workers = 4

        status_code = solver.Solve(model)
        status_name = solver.StatusName(status_code)

        if status_name in ("OPTIMAL", "FEASIBLE"):
            sessions = []
            daily_counts = {d: 0 for d in range(num_days)}
            scheduled_count = 0

            for i, task in enumerate(tasks):
                if solver.Value(is_scheduled[i]) == 1:
                    scheduled_count += 1
                    for t in range(num_slots):
                        if solver.Value(start_vars[(i, t)]) == 1:
                            start_dt = slots[t].dt
                            end_dt = start_dt + timedelta(minutes=task.duration_slots * self.config.slot_minutes)
                            daily_counts[slots[t].day_index] += task.duration_slots

                            sessions.append({
                                "task_id": task.id,
                                "subject_id": task.subject_id,
                                "subject_name": task.subject_name,
                                "topic_id": task.topic_id,
                                "topic_name": task.topic_name,
                                "assignment_id": task.assignment_id,
                                "session_type": task.task_type,
                                "start_at": start_dt.isoformat(),
                                "end_at": end_dt.isoformat(),
                                "slot_index": t,
                                "duration_minutes": task.duration_slots * self.config.slot_minutes,
                                "color": task.color,
                            })

            if scheduled_count == 0:
                reasons = self._diagnose_infeasibility(tasks, slots)
                return ScheduleOutput(
                    status="INFEASIBLE",
                    objective_value=0.0,
                    sessions=[],
                    infeasibility_reasons=reasons,
                    feasibility_rate=0.0,
                )

            feasibility_rate = scheduled_count / num_tasks if num_tasks > 0 else 1.0
            daily_vals = list(daily_counts.values())
            std_dev = (sum((v - (sum(daily_vals) / len(daily_vals))) ** 2 for v in daily_vals) / len(daily_vals)) ** 0.5

            return ScheduleOutput(
                status=status_name,
                objective_value=float(solver.ObjectiveValue()),
                sessions=sessions,
                daily_slot_counts=daily_counts,
                feasibility_rate=round(feasibility_rate, 3),
                workload_balance_std=round(std_dev, 2),
            )
        else:
            # Analyze infeasibility
            reasons = self._diagnose_infeasibility(tasks, slots)
            return ScheduleOutput(
                status="INFEASIBLE",
                objective_value=0.0,
                sessions=[],
                infeasibility_reasons=reasons,
                feasibility_rate=0.0,
            )

    def _diagnose_infeasibility(self, tasks: List[StudyTask], slots: List[SlotWindow]) -> List[str]:
        """Explains why a feasible schedule could not be created."""
        reasons = []
        total_needed_slots = sum(t.duration_slots for t in tasks)
        available_slots = sum(1 for s in slots if s.is_available)

        if total_needed_slots > available_slots:
            reasons.append(
                f"Total requested study time ({total_needed_slots * self.config.slot_minutes / 60:.1f} hrs) "
                f"exceeds total available free time ({available_slots * self.config.slot_minutes / 60:.1f} hrs)."
            )

        # Check deadlines
        for t in tasks:
            if t.deadline_slot is not None:
                avail_before_dl = sum(1 for s in slots[:t.deadline_slot + 1] if s.is_available)
                if avail_before_dl < t.duration_slots:
                    reasons.append(
                        f"Task '{t.subject_name}' has deadline before sufficient available study slots exist."
                    )

        if not reasons:
            reasons.append(
                "Hard constraints (daily cap, break rules, or non-overlapping hours) prevented placing all sessions."
            )
        return reasons

    def _solve_heuristic(
        self,
        tasks: List[StudyTask],
        slots: List[SlotWindow],
        pinned_sessions: Optional[List[Dict[str, Any]]] = None,
    ) -> ScheduleOutput:
        """Fast greedy priority-based heuristic fallback."""
        num_slots = len(slots)
        slots_per_day = (24 * 60) // self.config.slot_minutes
        num_days = max(1, num_slots // slots_per_day)

        occupied = [not s.is_available for s in slots]
        sessions = []
        daily_counts = {d: 0 for d in range(num_days)}

        # Sort tasks by priority descending and deadline ascending
        sorted_tasks = sorted(
            tasks,
            key=lambda x: (-x.priority, x.deadline_slot if x.deadline_slot is not None else 999999)
        )

        scheduled_count = 0
        for task in sorted_tasks:
            dur = task.duration_slots
            best_slot = None

            for t in range(num_slots - dur + 1):
                if t < task.earliest_slot:
                    continue
                if task.deadline_slot is not None and t + dur - 1 > task.deadline_slot:
                    break

                day = slots[t].day_index
                if slots[t + dur - 1].day_index != day:
                    continue
                if daily_counts[day] + dur > self.config.daily_max_slots:
                    continue

                # Check if contiguous slots are free
                if all(not occupied[t + k] for k in range(dur)):
                    best_slot = t
                    break

            if best_slot is not None:
                scheduled_count += 1
                for k in range(dur):
                    occupied[best_slot + k] = True
                # Add break
                for b in range(self.config.break_slots):
                    if best_slot + dur + b < num_slots:
                        occupied[best_slot + dur + b] = True

                day = slots[best_slot].day_index
                daily_counts[day] += dur
                start_dt = slots[best_slot].dt
                end_dt = start_dt + timedelta(minutes=dur * self.config.slot_minutes)

                sessions.append({
                    "task_id": task.id,
                    "subject_id": task.subject_id,
                    "subject_name": task.subject_name,
                    "topic_id": task.topic_id,
                    "topic_name": task.topic_name,
                    "assignment_id": task.assignment_id,
                    "session_type": task.task_type,
                    "start_at": start_dt.isoformat(),
                    "end_at": end_dt.isoformat(),
                    "slot_index": best_slot,
                    "duration_minutes": dur * self.config.slot_minutes,
                    "color": task.color,
                })

        feasibility_rate = scheduled_count / len(tasks) if tasks else 1.0
        return ScheduleOutput(
            status="FEASIBLE" if scheduled_count > 0 else "INFEASIBLE",
            objective_value=float(scheduled_count * 100),
            sessions=sessions,
            daily_slot_counts=daily_counts,
            feasibility_rate=round(feasibility_rate, 3),
        )
