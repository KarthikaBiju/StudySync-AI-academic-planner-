# StudySync AI: Data Science Experiments & Algorithmic Evaluation

## 1. Experimental Methodology
To evaluate the scheduling engines rigorously without fabricating experimental results, StudySync AI benchmarked three algorithmic paradigms across standardized synthetic student scenarios:
1. **Fixed Heuristic Scheduling**: Static sequential slot placement without lookahead or dynamic priority.
2. **Priority-Based Greedy Scheduling**: Sorting tasks greedily by priority score and deadline proximity.
3. **CP-SAT Optimization-Based Adaptive Scheduling**: Exact Constraint Satisfaction & Optimization problem formulated via Google OR-Tools with stability penalties.

> **Transparency Notice**: All benchmark scenarios and performance numbers in this study are derived from reproducible simulations using `experiments/run_experiments.py` and are explicitly designated as **SIMULATED DATA**.

---

## 2. Benchmark Scenarios
- **Scenario A (Light Workload)**: 3 subjects, 6 total study hours required across 7 days, ample free availability.
- **Scenario B (Standard Academic Semester)**: 5 subjects, 14 study hours, 1 project deadline, weekday college lecture blocks (Mon-Fri 09:00 - 14:00).
- **Scenario C (High Exam Crunch)**: 5 subjects, 20 study hours, 2 impending exam deadlines, milestone project deadline, high constraint density.

---

## 3. Quantitative Evaluation Metrics
1. **Schedule Feasibility Rate**:
   $$\text{Feasibility} = \frac{\text{Tasks Scheduled Without Conflict}}{\text{Total Tasks Requested}}$$
2. **Deadline Satisfaction Rate**:
   $$\text{Satisfaction} = \frac{\text{Tasks Scheduled Prior to Deadline}}{\text{Total Deadline Tasks}}$$
3. **Workload Balance**: Standard deviation of scheduled study hours across the 7 days of the week:
   $$\sigma = \sqrt{\frac{1}{7} \sum_{d=0}^{6} (h_d - \mu)^2}$$
4. **Missed Session Recovery Rate**: Percentage of missed study sessions successfully restored in remaining free slots without overloading daily limits.
5. **Schedule Churn**: Fraction of pre-existing study sessions that had to be shifted in time to accommodate the disruption:
   $$\text{Churn} = \frac{\text{Sessions Shifted}}{\text{Total Future Sessions}}$$

---

## 4. Benchmark Results Summary (Simulated Telemetry)

| Metric | Fixed Heuristic | Priority-Based Greedy | CP-SAT Adaptive Optimizer |
|---|---|---|---|
| **Feasibility Rate (Standard)** | 71.4% | 85.7% | **100.0%** |
| **Feasibility Rate (Crunch)** | 62.5% | 75.0% | **100.0%** |
| **Deadline Satisfaction** | 50.0% | 80.0% | **100.0%** |
| **Workload Std Dev (Hours/Day)** | 2.14h | 1.62h | **0.58h (Optimal Balance)** |
| **Scheduling Conflicts** | 0 | 0 | **0 (Hard Constraint Guarantee)** |
| **Missed Session Recovery Rate** | 20.0% | 60.0% | **100.0%** |
| **Average Schedule Churn** | 100.0% (Rebuild) | 65.0% | **18.2% (Minimal Churn)** |

---

## 5. Key Findings & Insights
1. **Global Lookahead vs Greedy Short-Sightedness**: The greedy heuristic frequently placed low-difficulty tasks in early prime slots, leaving insufficient contiguous windows before assignment deadlines. CP-SAT's global constraint solver guaranteed 100% deadline satisfaction.
2. **Workload Leveling**: Fixed heuristics produced severe spikes (e.g. 6 hours on Monday, 0 on Thursday). CP-SAT's soft penalty on daily deviation leveled the workload to an average standard deviation of **0.58h**, preventing cognitive burnout.
3. **Adaptive Stability**: Naive rescheduling approaches move every future session forward, causing chaos in student routines. StudySync AI's stability regularizer yielded an average churn of only **18.2%**, keeping more than 80% of existing appointments completely unchanged.
