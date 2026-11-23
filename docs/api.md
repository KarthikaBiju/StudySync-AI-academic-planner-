# StudySync AI: RESTful API Reference

All requests and responses use JSON (`Content-Type: application/json`).
Endpoints marked with **[JWT]** require an HTTP header: `Authorization: Bearer <token>`.

---

## 1. Authentication (`/api/auth`)

### `POST /api/auth/register`
Creates a student user account, student profile, and default preferences in a single transaction.
- **Request Body**:
  ```json
  {
    "email": "student@university.edu",
    "password": "Password123!",
    "name": "Alex Student",
    "institution": "MIT",
    "course": "Computer Science",
    "semester": 4,
    "daily_study_hours": 4.0,
    "preferred_start_time": "09:00",
    "preferred_end_time": "21:00",
    "session_minutes": 60,
    "min_session_minutes": 30,
    "max_session_minutes": 120,
    "break_minutes": 10
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "token": "eyJhbGciOi...",
    "user": { "id": 1, "email": "student@university.edu" },
    "profile": { "name": "Alex Student", "semester": 4, "daily_study_hours": 4.0 },
    "preferences": { "theme": "system", "notifications_enabled": true }
  }
  ```

### `POST /api/auth/login`
- **Request Body**:
  ```json
  { "email": "student@university.edu", "password": "Password123!" }
  ```
- **Response (200 OK)**: Returns JWT bearer token and user payload.

### `GET /api/auth/me` [JWT]
Fetches current session user, profile, and preferences.

---

## 2. Subjects & Topics (`/api/subjects`, `/api/topics`)

### `GET /api/subjects` [JWT]
Lists all subjects with their chapters/topics.

### `POST /api/subjects` [JWT]
- **Request Body**:
  ```json
  {
    "name": "Machine Learning",
    "difficulty": 4,
    "priority": 5,
    "color": "#8b5cf6",
    "target_weekly_hours": 6.0
  }
  ```

### `POST /api/subjects/:id/topics` [JWT]
Adds a syllabus topic to a subject.
- **Request Body**:
  ```json
  {
    "name": "Backpropagation & Gradient Descent",
    "estimated_hours": 2.5,
    "status": "not_started"
  }
  ```

---

## 3. Availability Blocks (`/api/availability`)

### `GET /api/availability` [JWT]
Lists recurring unavailable blocks (college lectures, commutes).

### `POST /api/availability` [JWT]
- **Request Body**:
  ```json
  {
    "day_of_week": 0,
    "start_time": "09:00",
    "end_time": "14:00",
    "kind": "college",
    "label": "Monday Lectures"
  }
  ```

---

## 4. Timetable Generation & Sessions (`/api/timetables`, `/api/sessions`)

### `POST /api/timetables/generate` [JWT]
Executes Google OR-Tools CP-SAT solver and persists the generated weekly schedule.
- **Request Body**:
  ```json
  {
    "name": "Midterm Prep Week",
    "week_start": "2026-11-23",
    "days_ahead": 7,
    "include_revisions": true,
    "include_assignments": true
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "timetable": { "id": 1, "name": "Midterm Prep Week", "session_count": 14 },
    "solver_status": "OPTIMAL",
    "feasibility_rate": 1.0,
    "workload_balance_std": 0.45,
    "infeasibility_reasons": []
  }
  ```

### `GET /api/timetables/active` [JWT]
Returns the active timetable with all study sessions.

### `PUT /api/sessions/:id` [JWT]
Updates session status (`planned`, `completed`, `missed`, `rescheduled`).

---

## 5. Adaptive Rescheduling (`/api/reschedule`)

### `GET /api/reschedule/detect-missed` [JWT]
Scans past sessions that were never completed, marks them as `missed`, and creates alerts.

### `POST /api/reschedule/propose-missed` [JWT]
Calculates minimal-churn replacement slots for a missed session.
- **Request Body**:
  ```json
  { "session_id": 42 }
  ```
- **Response (200 OK)**: Returns `RescheduleProposal` object with `moved_sessions`, `new_sessions`, and `churn_score`.

### `POST /api/reschedule/confirm` [JWT]
Applies student-approved reschedule proposal to the database.

---

## 6. Spaced Repetition (`/api/revisions`)

### `GET /api/revisions/due` [JWT]
Lists topics whose SM-2 retention intervals have elapsed.

### `POST /api/revisions/log` [JWT]
Records active recall assessment (1 to 5) and computes next revision date.
- **Request Body**:
  ```json
  {
    "topic_id": 12,
    "understanding": 4
  }
  ```

---

## 7. Analytics & Recommendations (`/api/analytics`, `/api/recommendations`)

### `GET /api/analytics/dashboard` [JWT]
Aggregates authentic database telemetry: total hours, weekly hours, planned vs actual daily distribution, and subject breakdown.

### `GET /api/recommendations` [JWT]
Produces explainable recommendations on what to study next and weekly hours allocation.

---

## 8. AI Study Assistant (`/api/assistant`)

### `POST /api/assistant/chat` [JWT]
Context-aware academic query assistant.
- **Request Body**:
  ```json
  { "message": "What should I study today?" }
  ```
- **Response (200 OK)**:
  ```json
  {
    "reply": "Your highest priority right now is **Binary Search Trees** (Data Structures)...",
    "action": { "type": "navigate", "route": "/revisions", "label": "Start Revision" },
    "timestamp": "2026-11-20T10:45:00"
  }
  ```
