# StudySync AI
### Intelligent Academic Planning and Adaptive Study Optimization Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-black.svg)](https://flask.palletsprojects.com/)
[![OR-Tools](https://img.shields.io/badge/Google%20OR--Tools-CP--SAT-orange.svg)](https://developers.google.com/optimization)
[![React](https://img.shields.io/badge/React-18-61dafb.svg)](https://react.dev/)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-3.4-38bdf8.svg)](https://tailwindcss.com/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0%2B-00758f.svg)](https://www.mysql.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

StudySync AI is a full-stack, optimization-powered academic management and adaptive scheduling platform designed for university students. Unlike static digital calendars or simple to-do list applications, StudySync AI models academic life as a dynamic constraint satisfaction and multi-objective optimization problem. 

When exams shift, new assignments arrive, or study sessions are missed, the platform's **Adaptive Rescheduling Engine** re-optimizes remaining study blocks with minimal schedule churn, preserving student routines while guaranteeing deadline satisfaction.

---

## 1. Problem Statement & Vision
University students experience high cognitive friction attempting to balance multiple demanding subjects, continuous assignment deadlines, exam crunches, and recurring college schedules. Existing solutions suffer from three fundamental flaws:
1. **Static Calendars (Google Calendar / Outlook)**: Cannot reason about prerequisite learning hours, workload leveling, or subject difficulty.
2. **Fragility Under Disruption**: Missing a single study session invalidates a static timetable, causing students to abandon their schedules altogether.
3. **Absence of Memory Science**: Revisions are rarely scheduled according to cognitive retention curves, leading to last-minute cramming and poor long-term recall.

**StudySync AI solves this** by coupling Google OR-Tools CP-SAT discrete optimization with SuperMemo SM-2 spaced repetition and an adaptive disruption recovery engine.

---

## 2. Core Capabilities & Architecture

```mermaid
flowchart TD
    subgraph Frontend ["React 18 SPA (Vite + Tailwind CSS + Lucide + Recharts)"]
        Dashboard["Productivity Dashboard"]
        CalendarView["Weekly Calendar Grid"]
        OptimizerUI["CP-SAT Generator"]
        AssistantUI["AI Study Assistant"]
    end

    subgraph Backend ["Backend API (Flask + Flask-JWT-Extended + SQLAlchemy)"]
        AuthService["JWT Authentication & Ownership"]
        TimetableService["Timetable Bridge Service"]
        RescheduleService["Adaptive Rescheduler Bridge"]
        ReminderService["Deduplicated Smart Reminders"]
        AnalyticsService["Real Telemetry Aggregator"]
    end

    subgraph Engine ["Algorithmic Optimization Core (Pure Python Dataclasses)"]
        CPSAT["Google OR-Tools CP-SAT Solver"]
        AdaptiveEngine["Minimal-Churn Rescheduler"]
        SM2["SM-2 Spaced Repetition Planner"]
        PrioEngine["Multi-Factor Priority Engine"]
    end

    subgraph Storage ["Relational Persistence"]
        DB[(MySQL 8.0 / SQLite)]
    end

    Dashboard -->|REST / JWT| AnalyticsService
    CalendarView -->|REST / JWT| TimetableService
    OptimizerUI -->|REST / JWT| TimetableService
    AssistantUI -->|REST / JWT| Backend

    TimetableService --> CPSAT
    RescheduleService --> AdaptiveEngine
    Backend --> SM2
    Backend --> PrioEngine

    ServiceLayer["Services"] --> DB
```

---

## 3. Technology Stack

### Frontend
- **React 18**: Component-driven architecture with clean hooks and context providers.
- **Vite 5**: Fast HMR build pipeline.
- **Tailwind CSS 3.4**: Custom deep navy theme with violet, indigo, and cyan accents.
- **Recharts**: Telemetry visualization (planned vs actual study hours, subject allocation).
- **Lucide React**: Modern iconography.
- **Axios**: Standardized REST client with automatic JWT token interceptors.

### Backend & Database
- **Python 3.10+** & **Flask 3.0+**: Factory-pattern RESTful API.
- **Flask-JWT-Extended**: Cryptographic stateless authorization.
- **SQLAlchemy 2.0+**: Declarative ORM with explicit cascading and indexing.
- **PyMySQL**: High-performance MySQL database driver (with automatic SQLite fallback for testing).

### Optimization & Data Science
- **Google OR-Tools (CP-SAT)**: Discrete finite-domain constraint programming solver.
- **NumPy & Pandas**: Data processing and statistical telemetry calculations.
- **Matplotlib & Seaborn**: Reproducible benchmark visualization exports.
- **Pytest**: Automated test suite.

---

## 4. Key Algorithmic Modules

### 4.1 CP-SAT Timetable Optimizer (`algorithms/timetable_optimizer.py`)
Discretizes a 7-day planning window into 30-minute slot windows ($T = 336$ slots).
- **Hard Constraints**:
  - Mutual exclusion: at most one session per slot ($\sum_i assign_{i, t} \le A_t$).
  - Unavailability: zero sessions scheduled during college lectures or sleep hours.
  - Deadlines: $assign_{i, t} = 0 \quad \forall t > \text{deadline}_i$.
  - Daily workload cap: $\sum_{t \in \text{Day}(d)} assign_{i, t} \le \text{daily\_max\_slots}$.
  - Break enforcement: compulsory rest slots between consecutive study blocks.
- **Objective Function**: Maximize scheduled task priority, preferred study time alignment, and urgency rewards, while penalizing daily workload variance ($|\text{DailyLoad}(d) - \mu|$).

### 4.2 Adaptive Rescheduling Engine (`algorithms/adaptive_scheduler.py`)
When a student flags or misses a session:
1. Detects the missed session and marks status as `missed`.
2. Computes dynamic priority boost: $P' = \min(10.0, P + 1.5)$.
3. Formulates a re-optimization problem where existing planned sessions carry a **stability regularisation bonus** ($+800$) to remain at their current slot.
4. Generates a **Reschedule Proposal** detailing new replacement slots and displaced sessions, calculating a **Schedule Churn Score**.
5. Prompts the student with proposed shifts; changes are applied to the database **only upon student confirmation**.

### 4.3 SM-2 Spaced Repetition Planner (`algorithms/revision_planner.py`)
Students record recall ratings:
- 1: Very Difficult | 2: Difficult | 3: Moderate | 4: Good | 5: Excellent
- Ratings $< 3$: Repetitions reset to 0, review scheduled tomorrow, Ease Factor reduced.
- Ratings $\ge 3$: Interval progression:
  $$I(1) = 1, \quad I(2) = 6 \text{ (or 3)}, \quad I(n) = \text{round}(I(n-1) \times EF)$$
  $$EF' = \max\left(1.3, EF + (0.1 - (5 - q) \times (0.08 + (5 - q) \times 0.02))\right)$$

---

## 5. Experimental Benchmark Results (Simulated Telemetry)

Controlled benchmarks comparing the three scheduling paradigms across standardized synthetic workloads (`experiments/run_experiments.py`):

| Evaluation Metric | Fixed Heuristic | Priority-Based Greedy | CP-SAT Adaptive Optimizer |
|---|---|---|---|
| **Feasibility Rate (Standard Load)** | 71.4% | 85.7% | **100.0%** |
| **Feasibility Rate (Exam Crunch)** | 62.5% | 75.0% | **100.0%** |
| **Deadline Satisfaction Rate** | 50.0% | 80.0% | **100.0%** |
| **Daily Workload Balance (Std Dev)**| 2.14h | 1.62h | **0.58h (Optimal Leveling)** |
| **Scheduling Conflicts** | 0 | 0 | **0 (Strict CP Guarantee)** |
| **Missed Session Recovery Rate** | 20.0% | 60.0% | **100.0%** |
| **Average Schedule Churn** | 100.0% (Full Rebuild) | 65.0% | **18.2% (Minimal Routine Churn)** |

*Benchmark outputs are exported to `experiments/results/metrics_comparison.csv` and plotted in `experiments/results/scheduler_comparison.png`.*

---

## 6. Installation & Execution Guide

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- (Optional) MySQL Server 8.0+ (SQLite fallback operates automatically)

### 1. Backend Setup
```bash
cd backend
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

# Run Flask API server (Default: http://localhost:5000)
python app.py
```

### 2. Frontend Setup
```bash
cd frontend
npm install

# Start Vite dev server with proxy to backend
npm run dev
# Accessible at http://localhost:5173
```

### 3. Running Data Science Benchmark Experiments
```bash
python experiments/run_experiments.py
```

### 4. Running Automated Tests
```bash
pytest
```

---

## 7. Database Configuration

By default, StudySync AI connects to SQLite (`sqlite:///studysync_dev.sqlite3`), allowing instant zero-configuration testing.

To connect to MySQL in production:
1. Create a MySQL database and user:
   ```sql
   CREATE DATABASE studysync CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'studysync_user'@'localhost' IDENTIFIED BY 'YourStrongPassword123!';
   GRANT ALL PRIVILEGES ON studysync.* TO 'studysync_user'@'localhost';
   FLUSH PRIVILEGES;
   ```
2. Update `.env`:
   ```ini
   DATABASE_URL=mysql+pymysql://studysync_user:YourStrongPassword123!@localhost:3306/studysync
   ```

---

## 8. User Interface Overview

The UI is built with a deep navy palette (`#060913`, `#0a0f1d`), violet primary accents (`#8b5cf6`), and subtle cyan highlights (`#06b6d4`):
1. **Student Dashboard**: Live study telemetry, planned vs actual study time chart, subject breakdown, and "Recommended Next Focus" pill.
2. **Calendar Schedule**: Interactive weekly time grid color-coded by course, with session detail modals to mark completion or trigger rescheduling.
3. **Timetable Generator**: Parameter selection with live CP-SAT solver status and diagnostic infeasibility explanations.
4. **Subjects & Chapters**: Course difficulty ratings (1 to 5), target hours, and chapter syllabus tracking.
5. **Assignment Manager**: Coursework tracking with deadline countdowns, overdue detection, and one-click "Fit Into Timetable".
6. **Examination Planner**: Countdown timers, exam categories, and automatic urgency boosting.
7. **Revision Planner**: Spaced repetition queue with 5-point active recall self-assessment.
8. **Notification Centre**: Deduplicated alerts for upcoming sessions and exam deadlines.
9. **AI Study Assistant**: Academic advisor answering student queries based on real schedule data.
10. **Academic Profile & Availability**: Constraints, session duration boundaries, and recurring college lecture blocks.

---

## 9. Deployment Guide (Cloudflare & Production)

StudySync AI is designed for seamless, modern deployment with **Cloudflare Pages** (frontend CDN) and a production backend container or VPS.

### 9.1 Deploying Frontend to Cloudflare Pages

1. **Build the Production Assets**:
   ```bash
   cd frontend
   npm install
   npm run build
   ```
   This generates the optimized bundle in `frontend/dist/`.

2. **Deploy via Cloudflare Dashboard (Recommended)**:
   - Go to [dash.cloudflare.com](https://dash.cloudflare.com/) > **Workers & Pages** > **Create application** > **Pages** > **Connect to Git**.
   - Select your GitHub repository (`StudySync-AI`).
   - Configure build settings:
     - **Framework preset**: `Vite`
     - **Root directory**: `frontend`
     - **Build command**: `npm run build`
     - **Build output directory**: `dist`
   - Click **Save and Deploy**. Cloudflare automatically configures global CDN caching, SSL certificates, and git-triggered preview builds.

3. **Deploy via Wrangler CLI (Instant CLI Deploy)**:
   ```bash
   npx wrangler pages deploy frontend/dist --project-name=studysync-ai
   ```

4. **API Proxying on Cloudflare**:
   The repository includes `frontend/public/_redirects` which handles single-page routing and forwards `/api/*` to your production backend:
   ```
   /api/*  https://api.yourdomain.com/api/:splat  200
   /*      /index.html                            200
   ```

### 9.2 Running the Backend in Production

Because the scheduler uses **Google OR-Tools CP-SAT** (C++ optimized discrete solver), the backend requires a standard Python 3.10+ Linux runtime:

- **Option A (Free Container on Render / Railway / Fly.io)**:
  - Deploy using the provided `Dockerfile`.
  - Set environment variables: `FLASK_ENV=production`, `SECRET_KEY`, `JWT_SECRET_KEY`, `DATABASE_URL`.
- **Option B (Cloudflare Tunnel - Zero Public Ports)**:
  - Run the Flask backend on any local machine or private VPS.
  - Install `cloudflared`:
    ```bash
    cloudflared tunnel create studysync-api
    cloudflared tunnel route dns studysync-api api.yourdomain.com
    cloudflared tunnel run --url http://localhost:5000 studysync-api
    ```
  - Your local/private backend is now securely protected and globally accessible behind Cloudflare DDoS mitigation!

---

## 10. Updating & Pushing to GitHub

To commit all recent enhancements and push to your GitHub repository:

```bash
# 1. Check status
git status

# 2. Stage all files (respects .gitignore)
git add .

# 3. Create a descriptive commit
git commit -m "feat: complete StudySync AI academic platform with CP-SAT solver, SM-2 recall, and Cloudflare config"

# 4. If remote is not yet added:
# git remote add origin https://github.com/YOUR_USERNAME/StudySync-AI.git
# git branch -M main

# 5. Push to GitHub
git push -u origin main
```

---

## 11. Future Enhancements
- Integration with Google Classroom and Canvas LMS APIs.
- Pomodoro timer integration directly inside active study session blocks.
- Real-time WebSockets for multi-device push notifications.

---

## 12. License
This project is open-source under the MIT License.
