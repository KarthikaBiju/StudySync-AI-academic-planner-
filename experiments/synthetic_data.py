"""Reproducible synthetic student data generator for algorithmic benchmark experiments.

Generates realistic student profiles and workloads for controlled benchmarking:
- Scenario A: Light semester workload
- Scenario B: Standard academic semester load
- Scenario C: High exam crunch period
- Scenario D: Heavily constrained schedule (tight availability)
"""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any, Dict, List

from algorithms.models import SchedulerConfig, SlotWindow, StudyTask
from algorithms.timetable_optimizer import generate_time_slots


@dataclass
class SyntheticStudentScenario:
    name: str
    description: str
    tasks: List[StudyTask]
    slots: List[SlotWindow]
    config: SchedulerConfig
    missed_task_indices: List[int]


def generate_scenarios(week_start: date = date(2026, 11, 23)) -> Dict[str, SyntheticStudentScenario]:
    """Generates 4 standardized scenarios for reproducible comparative evaluation."""
    scenarios = {}

    # -------------------------------------------------------------
    # Scenario A: Light Workload
    # 3 subjects, 12 required 30-min slots (6 hours), ample free time
    # -------------------------------------------------------------
    slots_a = generate_time_slots(
        week_start=week_start,
        days_ahead=7,
        slot_minutes=30,
        preferred_start=time(9, 0),
        preferred_end=time(20, 0),
    )
    tasks_a = [
        StudyTask(id="a_math_1", subject_id=1, subject_name="Calculus", duration_slots=2, difficulty=3, priority=3.0),
        StudyTask(id="a_math_2", subject_id=1, subject_name="Calculus", duration_slots=2, difficulty=3, priority=3.0),
        StudyTask(id="a_cs_1", subject_id=2, subject_name="Python", duration_slots=2, difficulty=2, priority=4.0),
        StudyTask(id="a_cs_2", subject_id=2, subject_name="Python", duration_slots=2, difficulty=2, priority=4.0),
        StudyTask(id="a_eng_1", subject_id=3, subject_name="English", duration_slots=2, difficulty=1, priority=2.0),
        StudyTask(id="a_eng_2", subject_id=3, subject_name="English", duration_slots=2, difficulty=1, priority=2.0),
    ]
    scenarios["Scenario_A_Light"] = SyntheticStudentScenario(
        name="Scenario A (Light Workload)",
        description="3 subjects, 6 total study hours, unconstrained schedule",
        tasks=tasks_a,
        slots=slots_a,
        config=SchedulerConfig(daily_max_slots=6),
        missed_task_indices=[1],
    )

    # -------------------------------------------------------------
    # Scenario B: Standard Academic Semester
    # 5 subjects, 28 slots (14 hours), college hours blocked Mon-Fri 09:00-14:00
    # -------------------------------------------------------------
    unavail_b = [
        {"day_of_week": d, "start_time": "09:00", "end_time": "14:00", "kind": "college", "label": "College Lectures"}
        for d in range(5)
    ]
    slots_b = generate_time_slots(
        week_start=week_start,
        days_ahead=7,
        slot_minutes=30,
        unavailable_windows=unavail_b,
        preferred_start=time(15, 0),
        preferred_end=time(22, 0),
    )
    # Deadline on Thursday evening (day 3, slot index approx 3 * 48 + 42 = 186)
    tasks_b = [
        StudyTask(id="b_algo_1", subject_id=1, subject_name="Algorithms", duration_slots=3, difficulty=4, priority=4.5),
        StudyTask(id="b_algo_2", subject_id=1, subject_name="Algorithms", duration_slots=3, difficulty=4, priority=4.5),
        StudyTask(id="b_db_1", subject_id=2, subject_name="Databases", duration_slots=2, difficulty=3, priority=3.5),
        StudyTask(id="b_db_2", subject_id=2, subject_name="Databases", duration_slots=2, difficulty=3, priority=3.5),
        StudyTask(id="b_os_1", subject_id=3, subject_name="Operating Systems", duration_slots=2, difficulty=4, priority=4.0),
        StudyTask(id="b_os_2", subject_id=3, subject_name="Operating Systems", duration_slots=2, difficulty=4, priority=4.0),
        StudyTask(id="b_assign", subject_id=1, subject_name="Algorithms Project", task_type="assignment", duration_slots=4, difficulty=4, priority=5.0, deadline_slot=180),
        StudyTask(id="b_stats_1", subject_id=4, subject_name="Statistics", duration_slots=2, difficulty=3, priority=3.0),
        StudyTask(id="b_ethics_1", subject_id=5, subject_name="AI Ethics", duration_slots=2, difficulty=2, priority=2.5),
    ]
    scenarios["Scenario_B_Standard"] = SyntheticStudentScenario(
        name="Scenario B (Standard Semester)",
        description="5 subjects + assignment deadline, weekday college schedule",
        tasks=tasks_b,
        slots=slots_b,
        config=SchedulerConfig(daily_max_slots=8),
        missed_task_indices=[0, 4],
    )

    # -------------------------------------------------------------
    # Scenario C: High Exam Crunch
    # 5 subjects, 40 slots (20 hours), 2 impending exams, tight deadlines
    # -------------------------------------------------------------
    tasks_c = [
        StudyTask(id="c_exam_rev_1", subject_id=1, subject_name="Compilers", task_type="study", duration_slots=4, difficulty=5, priority=9.5, deadline_slot=120),
        StudyTask(id="c_exam_rev_2", subject_id=1, subject_name="Compilers", task_type="revision", duration_slots=2, difficulty=5, priority=9.0, deadline_slot=120),
        StudyTask(id="c_math_rev_1", subject_id=2, subject_name="Linear Algebra", task_type="study", duration_slots=4, difficulty=4, priority=8.5, deadline_slot=220),
        StudyTask(id="c_math_rev_2", subject_id=2, subject_name="Linear Algebra", task_type="revision", duration_slots=2, difficulty=4, priority=8.0, deadline_slot=220),
        StudyTask(id="c_proj_assign", subject_id=3, subject_name="Capstone Milestone", task_type="assignment", duration_slots=6, difficulty=4, priority=9.0, deadline_slot=160),
        StudyTask(id="c_net_1", subject_id=4, subject_name="Computer Networks", duration_slots=3, difficulty=3, priority=5.0),
        StudyTask(id="c_net_2", subject_id=4, subject_name="Computer Networks", duration_slots=3, difficulty=3, priority=5.0),
        StudyTask(id="c_sec_1", subject_id=5, subject_name="Cybersecurity", duration_slots=3, difficulty=3, priority=4.0),
    ]
    scenarios["Scenario_C_Crunch"] = SyntheticStudentScenario(
        name="Scenario C (Exam Crunch)",
        description="Impending exams, long milestone assignment, high urgency",
        tasks=tasks_c,
        slots=slots_b,  # Same availability as B
        config=SchedulerConfig(daily_max_slots=10),
        missed_task_indices=[1, 5],
    )

    return scenarios
