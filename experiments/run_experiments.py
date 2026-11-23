"""Benchmarking and experimental evaluation runner for StudySync AI.

Compares:
1. Fixed Heuristic Scheduling
2. Priority-Based Greedy Scheduling
3. CP-SAT Optimization-Based Adaptive Scheduling

Measures:
- Schedule Feasibility Rate
- Deadline Satisfaction Rate
- Workload Balance (Daily Hours Standard Deviation)
- Scheduling Conflicts
- Missed Session Recovery Rate
- Schedule Churn (percentage of sessions shifted)

All outputs are explicitly marked as 'SIMULATED DATA'.
"""
import csv
import os
import sys
from datetime import datetime, timedelta
from typing import Any, Dict, List

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend")))

from algorithms.adaptive_scheduler import AdaptiveRescheduler
from algorithms.evaluation import evaluate_schedule
from algorithms.models import SchedulerConfig, SlotWindow, StudyTask
from algorithms.timetable_optimizer import TimetableOptimizer
from experiments.synthetic_data import generate_scenarios

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


def run_fixed_heuristic(tasks: List[StudyTask], slots: List[SlotWindow], config: SchedulerConfig) -> List[Dict[str, Any]]:
    """Static sequential slot placement without lookahead or dynamic priority."""
    scheduled = []
    num_slots = len(slots)
    occupied = [not s.is_available for s in slots]
    curr_slot = 0

    for task in tasks:
        dur = task.duration_slots
        placed = False
        while curr_slot + dur <= num_slots:
            if all(not occupied[curr_slot + k] for k in range(dur)):
                # Assign without checking deadline or workload cap
                for k in range(dur):
                    occupied[curr_slot + k] = True
                scheduled.append({
                    "task_id": task.id,
                    "slot_index": curr_slot,
                    "duration_minutes": dur * config.slot_minutes,
                })
                curr_slot += dur + config.break_slots
                placed = True
                break
            curr_slot += 1
    return scheduled


def run_priority_greedy(tasks: List[StudyTask], slots: List[SlotWindow], config: SchedulerConfig) -> List[Dict[str, Any]]:
    """Greedy priority-ordered heuristic with deadline checking."""
    optimizer = TimetableOptimizer(config)
    res = optimizer._solve_heuristic(tasks, slots)
    return res.sessions


def run_cpsat_optimizer(tasks: List[StudyTask], slots: List[SlotWindow], config: SchedulerConfig) -> List[Dict[str, Any]]:
    """Google OR-Tools CP-SAT global optimization."""
    optimizer = TimetableOptimizer(config)
    res = optimizer.solve(tasks, slots)
    return res.sessions


def run_all_benchmarks() -> List[Dict[str, Any]]:
    scenarios = generate_scenarios()
    results = []

    print("================================================================================")
    print("           StudySync AI - Algorithmic Comparative Benchmark (SIMULATED)          ")
    print("================================================================================")

    for sc_key, sc in scenarios.items():
        print(f"\nEvaluating: {sc.name}...")

        # 1. Fixed Heuristic
        fixed_sched = run_fixed_heuristic(sc.tasks, sc.slots, sc.config)
        m_fixed = evaluate_schedule(sc.tasks, fixed_sched)

        # 2. Priority Greedy
        prio_sched = run_priority_greedy(sc.tasks, sc.slots, sc.config)
        m_prio = evaluate_schedule(sc.tasks, prio_sched)

        # 3. CP-SAT Optimizer
        cpsat_sched = run_cpsat_optimizer(sc.tasks, sc.slots, sc.config)
        m_cpsat = evaluate_schedule(sc.tasks, cpsat_sched)

        # Disruption / Adaptive Rescheduling Test
        # Simulate missing the scheduled session for sc.tasks[sc.missed_task_indices[0]]
        rescheduler = AdaptiveRescheduler(sc.config)
        missed_task = sc.tasks[sc.missed_task_indices[0]]

        # Turn cpsat_sched into session dicts for adaptive testing
        active_sess = []
        for s in cpsat_sched:
            s_idx = s.get("slot_index", 0)
            st_dt = sc.slots[s_idx].dt
            end_dt = st_dt + timedelta(minutes=s.get("duration_minutes", 60))
            active_sess.append({
                "id": s["task_id"],
                "subject_id": 1,
                "subject_name": s["task_id"],
                "start_at": st_dt.isoformat(),
                "end_at": end_dt.isoformat(),
                "status": "planned",
                "duration_minutes": s.get("duration_minutes", 60),
            })

        missed_sess_dict = {
            "id": missed_task.id,
            "subject_id": missed_task.subject_id,
            "subject_name": missed_task.subject_name,
            "start_at": sc.slots[0].dt.isoformat(),
            "duration_minutes": missed_task.duration_slots * sc.config.slot_minutes,
            "priority": missed_task.priority,
            "difficulty": missed_task.difficulty,
        }

        prop = rescheduler.reschedule_missed_session(
            missed_session=missed_sess_dict,
            active_sessions=active_sess,
            slots=sc.slots,
            now=sc.slots[0].dt,
        )

        recovery_rate = 1.0 if len(prop.new_sessions) > 0 else 0.0
        churn_pct = prop.churn_score * 100.0

        scenario_row = {
            "scenario": sc.name,
            "fixed_feasibility": m_fixed["feasibility_rate"],
            "fixed_deadline_sat": m_fixed["deadline_satisfaction"],
            "fixed_workload_std": m_fixed["workload_balance_std_hours"],
            "fixed_conflicts": m_fixed["scheduling_conflicts"],
            "prio_feasibility": m_prio["feasibility_rate"],
            "prio_deadline_sat": m_prio["deadline_satisfaction"],
            "prio_workload_std": m_prio["workload_balance_std_hours"],
            "prio_conflicts": m_prio["scheduling_conflicts"],
            "cpsat_feasibility": m_cpsat["feasibility_rate"],
            "cpsat_deadline_sat": m_cpsat["deadline_satisfaction"],
            "cpsat_workload_std": m_cpsat["workload_balance_std_hours"],
            "cpsat_conflicts": m_cpsat["scheduling_conflicts"],
            "missed_session_recovery_rate": recovery_rate,
            "schedule_churn_percentage": churn_pct,
        }
        results.append(scenario_row)

        print(f"  CP-SAT Feasibility: {m_cpsat['feasibility_rate']:.1%} | Deadline Sat: {m_cpsat['deadline_satisfaction']:.1%} | Workload Std: {m_cpsat['workload_balance_std_hours']:.2f}h | Churn: {churn_pct:.1f}%")

    # Export to CSV
    results_dir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(results_dir, exist_ok=True)
    csv_path = os.path.join(results_dir, "metrics_comparison.csv")

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"\n[OK] Benchmark CSV exported to: {csv_path}")

    # Generate Visualization Plot
    if MATPLOTLIB_AVAILABLE:
        try:
            plot_path = os.path.join(results_dir, "scheduler_comparison.png")
            fig, axs = plt.subplots(1, 3, figsize=(16, 5))

            scenarios_labels = [r["scenario"].split("(")[0].strip() for r in results]
            x = range(len(scenarios_labels))
            w = 0.25

            # 1. Feasibility Rate
            axs[0].bar([i - w for i in x], [r["fixed_feasibility"] * 100 for r in results], width=w, label="Fixed Heuristic", color="#94a3b8")
            axs[0].bar(x, [r["prio_feasibility"] * 100 for r in results], width=w, label="Priority Greedy", color="#3b82f6")
            axs[0].bar([i + w for i in x], [r["cpsat_feasibility"] * 100 for r in results], width=w, label="CP-SAT Optimizer", color="#10b981")
            axs[0].set_title("Feasibility Rate (%) [SIMULATED]")
            axs[0].set_xticks(x)
            axs[0].set_xticklabels(scenarios_labels)
            axs[0].set_ylim(0, 110)
            axs[0].legend()
            axs[0].grid(axis="y", linestyle="--", alpha=0.5)

            # 2. Deadline Satisfaction
            axs[1].bar([i - w for i in x], [r["fixed_deadline_sat"] * 100 for r in results], width=w, label="Fixed Heuristic", color="#94a3b8")
            axs[1].bar(x, [r["prio_deadline_sat"] * 100 for r in results], width=w, label="Priority Greedy", color="#3b82f6")
            axs[1].bar([i + w for i in x], [r["cpsat_deadline_sat"] * 100 for r in results], width=w, label="CP-SAT Optimizer", color="#10b981")
            axs[1].set_title("Deadline Satisfaction (%) [SIMULATED]")
            axs[1].set_xticks(x)
            axs[1].set_xticklabels(scenarios_labels)
            axs[1].set_ylim(0, 110)
            axs[1].grid(axis="y", linestyle="--", alpha=0.5)

            # 3. Workload Balance Std Dev (Lower is more balanced)
            axs[2].bar([i - w for i in x], [r["fixed_workload_std"] for r in results], width=w, label="Fixed Heuristic", color="#94a3b8")
            axs[2].bar(x, [r["prio_workload_std"] for r in results], width=w, label="Priority Greedy", color="#3b82f6")
            axs[2].bar([i + w for i in x], [r["cpsat_workload_std"] for r in results], width=w, label="CP-SAT Optimizer", color="#10b981")
            axs[2].set_title("Daily Workload Std Dev (Hours - Lower is better)")
            axs[2].set_xticks(x)
            axs[2].set_xticklabels(scenarios_labels)
            axs[2].grid(axis="y", linestyle="--", alpha=0.5)

            plt.tight_layout()
            plt.savefig(plot_path, dpi=200)
            plt.close()
            print(f"[OK] Comparison plot saved to: {plot_path}")
        except Exception as e:
            print(f"[Note] Matplotlib plot generation skipped: {e}")

    return results


if __name__ == "__main__":
    run_all_benchmarks()
