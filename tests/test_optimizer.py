"""Unit tests for the CP-SAT Timetable Optimizer."""
from datetime import date, datetime, time, timedelta

from algorithms.models import SchedulerConfig, StudyTask
from algorithms.timetable_optimizer import TimetableOptimizer, generate_time_slots


def test_optimizer_respects_unavailability_and_no_overlaps():
    week_start = date(2026, 11, 23)  # Monday
    # Mark Monday 10:00 - 14:00 unavailable
    unavail = [{"day_of_week": 0, "start_time": "10:00", "end_time": "14:00", "kind": "college"}]

    slots = generate_time_slots(
        week_start=week_start,
        days_ahead=2,
        slot_minutes=30,
        unavailable_windows=unavail,
        preferred_start=time(9, 0),
        preferred_end=time(20, 0),
    )

    tasks = [
        StudyTask(id="task_1", subject_id=1, subject_name="Math", duration_slots=2, priority=5.0),
        StudyTask(id="task_2", subject_id=2, subject_name="Physics", duration_slots=2, priority=4.0),
        StudyTask(id="task_3", subject_id=3, subject_name="Chemistry", duration_slots=2, priority=3.0),
    ]

    config = SchedulerConfig(slot_minutes=30, daily_max_slots=6, break_slots=1)
    optimizer = TimetableOptimizer(config)
    solution = optimizer.solve(tasks, slots)

    assert solution.status in ("OPTIMAL", "FEASIBLE")
    assert len(solution.sessions) == 3

    # Verify no session scheduled inside Monday 10:00-14:00
    for sess in solution.sessions:
        st = datetime.fromisoformat(sess["start_at"])
        if st.date() == week_start:
            # Monday
            assert not (time(10, 0) <= st.time() < time(14, 0))

    # Verify no overlapping slots
    occupied_slots = set()
    for sess in solution.sessions:
        slot_idx = sess["slot_index"]
        dur = sess["duration_minutes"] // 30
        for k in range(dur):
            assert (slot_idx + k) not in occupied_slots
            occupied_slots.add(slot_idx + k)


def test_infeasible_situation_detected():
    week_start = date(2026, 11, 23)
    slots = generate_time_slots(week_start=week_start, days_ahead=1, slot_minutes=30)
    # Mark every single slot unavailable
    for s in slots:
        s.is_available = False

    tasks = [
        StudyTask(id="t_impossible", subject_id=1, subject_name="Overloaded", duration_slots=4, priority=5.0)
    ]
    optimizer = TimetableOptimizer(SchedulerConfig(slot_minutes=30))
    solution = optimizer.solve(tasks, slots)

    assert solution.status == "INFEASIBLE"
    assert len(solution.sessions) == 0
    assert len(solution.infeasibility_reasons) > 0
