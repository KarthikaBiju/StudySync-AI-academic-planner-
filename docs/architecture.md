# StudySync AI: Architectural Design Document

## 1. System Overview
StudySync AI is an intelligent academic planning and adaptive study optimization platform designed for college and university students. The platform solves the fundamental flaw of static calendars: when a student falls behind or unexpected academic demands arise, static plans collapse. StudySync AI combines:
1. **Google OR-Tools CP-SAT**: An exact Constraint Satisfaction & Optimization engine over discrete 30-minute time windows.
2. **Adaptive Rescheduling Engine**: Minimal-churn re-optimization with stability penalties to restore missed sessions and absorb urgent deadlines.
3. **SuperMemo SM-2 Spaced Repetition**: Memory retention scheduling based on student-reported topic understanding levels.
4. **Multi-Factor Priority Engine**: Explainable academic scoring combining exam proximity, assignment deadlines, subject difficulty, and study deficit.

```mermaid
flowchart TD
    subgraph Frontend ["Frontend Layer (React 18 + Vite + Tailwind CSS)"]
        UI["Student Dashboard & FullCalendar UI"]
        Recharts["Telemetry & Analytics Charts"]
        AssistantUI["AI Study Assistant Interface"]
    end

    subgraph Backend ["Backend API Layer (Flask RESTful API)"]
        Auth["JWT Auth & Security"]
        Routes["Resource Blueprints (Timetables, Tasks, Revisions)"]
        ServiceLayer["Business Services (Timetable, Reschedule, Reminders)"]
    end

    subgraph Algorithms ["Pure Algorithmic Layer (Python Dataclasses)"]
        CPSAT["Google OR-Tools CP-SAT Optimizer"]
        Adaptive["Adaptive Rescheduling Engine"]
        SM2["SM-2 Spaced Repetition Engine"]
        PrioEngine["Multi-Factor Priority Engine"]
    end

    subgraph Database ["Persistence Layer"]
        MySQL["MySQL Database (SQLAlchemy ORM)"]
        SQLite["SQLite (Local Dev & Test Fallback)"]
    end

    UI -->|RESTful JSON / JWT| Routes
    Routes --> ServiceLayer
    ServiceLayer -->|Convert Rows to Dataclasses| Algorithms
    ServiceLayer -->|Persist Schedules & Telemetry| Database
```

## 2. Layered Decoupling Principle
A central architectural decision in StudySync AI is that all optimization algorithms in `algorithms/` are implemented as pure Python functions operating exclusively on standalone dataclasses (`StudyTask`, `SlotWindow`, `SchedulerConfig`). 
- **Zero DB/Flask Imports in Algorithms**: Algorithms have no dependency on Flask, Web frameworks, or SQLAlchemy.
- **Unit Testability**: The optimizer can be evaluated and benchmarked on synthetic workloads independently of the database.
- **Service Layer Bridge**: `backend/services/` maps SQLAlchemy rows into algorithm dataclasses and persists optimizer results back to relational tables.

## 3. Mathematical Optimization Formulation (CP-SAT)
### 3.1 Discrete Slot Windows
The planning horizon (typically 7 days, 168 hours) is discretized into 30-minute slots:
$$T = \text{days\_ahead} \times 48$$
Each slot $t \in \{0, \dots, T-1\}$ has:
- Availability: $A_t \in \{0, 1\}$ (0 during night hours $00:00-07:00$ and user-defined unavailability blocks).
- Preference Weight: $W_{\text{pref}}(t) \in [0.6, 1.2]$ (higher inside student-preferred study hours).

### 3.2 Decision Variables
For each task $i \in \{0, \dots, N-1\}$ and slot $t \in \{0, \dots, T-1\}$:
- $start_{i, t} \in \{0, 1\}$: indicates whether task $i$ starts at slot $t$.
- $assign_{i, t} \in \{0, 1\}$: indicates whether task $i$ occupies slot $t$.
- $is\_scheduled_i \in \{0, 1\}$: indicates whether task $i$ was scheduled within the horizon.

### 3.3 Hard Constraints
1. **Contiguous Duration**:
   $$\sum_{t=0}^{T-1} start_{i, t} = is\_scheduled_i$$
   $$assign_{i, t} = \sum_{k=0}^{L_i - 1} start_{i, t - k}$$
2. **No Overlaps & Unavailability**:
   $$\sum_{i=0}^{N-1} assign_{i, t} \le A_t \quad \forall t \in \{0, \dots, T-1\}$$
3. **Deadlines & Earliest Start**:
   $$assign_{i, t} = 0 \quad \forall t > \text{deadline\_slot}_i \quad \text{or} \quad t < \text{earliest\_slot}_i$$
4. **Daily Workload Cap**:
   $$\sum_{i=0}^{N-1} \sum_{t \in \text{Day}(d)} assign_{i, t} \le \text{daily\_max\_slots} \quad \forall d$$
5. **Session Gap / Break Constraints**:
   $$start_{i, t} + start_{j, t + L_i + b} \le 1 \quad \forall b < \text{break\_slots}$$

### 3.4 Multi-Objective Function
$$\max \sum_{i} \left[ P_i \cdot 100 \cdot is\_scheduled_i + \sum_{t} start_{i, t} \cdot (W_{\text{pref}}(t) + \text{Urgency}(i, t) + W_{\text{stability}}(i, t)) \right] - \sum_{d} 15 \cdot |\text{DailyLoad}(d) - \mu|$$
Where:
- $P_i$ is multi-factor priority.
- $\text{Urgency}(i, t)$ encourages earlier scheduling for impending deadlines.
- $W_{\text{stability}}(i, t)$ rewards preserving existing sessions during adaptive rescheduling.
- $|\text{DailyLoad}(d) - \mu|$ enforces workload leveling across the week.
