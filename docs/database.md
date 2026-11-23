# StudySync AI: Relational Database Schema & Setup Guide

## 1. Database Architecture
StudySync AI uses MySQL (via `pymysql`) in production environments and SQLite for localized development and automated test suites (`:memory:`).

### Entity Relationship Diagram
```mermaid
erDiagram
    USERS ||--|| STUDENT_PROFILES : has
    USERS ||--|| USER_PREFERENCES : has
    USERS ||--o{ AVAILABILITY : configures
    USERS ||--o{ SUBJECTS : studies
    SUBJECTS ||--o{ TOPICS : contains
    USERS ||--o{ ASSIGNMENTS : submits
    USERS ||--o{ EXAMINATIONS : sits
    USERS ||--o{ TIMETABLES : generates
    TIMETABLES ||--o{ STUDY_SESSIONS : contains
    SUBJECTS ||--o{ STUDY_SESSIONS : classifies
    TOPICS ||--o{ REVISION_RECORDS : tracks
    USERS ||--o{ STUDY_LOGS : records
    USERS ||--o{ GOALS : sets
    USERS ||--o{ NOTIFICATIONS : receives
```

## 2. Table Specifications

### `users`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Unique student user identifier |
| `email` | VARCHAR(254) | UNIQUE, NOT NULL | Account email |
| `password_hash` | VARCHAR(255) | NOT NULL | Salted scrypt password hash |
| `created_at` | DATETIME | NOT NULL | Account creation timestamp (UTC) |

### `student_profiles`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Profile record ID |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), UNIQUE | Owner user reference |
| `name` | VARCHAR(120) | NOT NULL | Student's full name |
| `institution` | VARCHAR(160) | NULL | College / University name |
| `course` | VARCHAR(160) | NULL | Major / Course of study |
| `semester` | INT | NULL | Current academic semester |
| `academic_goals` | TEXT | NULL | Long-term academic milestones |
| `daily_study_hours` | FLOAT | NOT NULL, DEFAULT 4.0 | Max daily study target |
| `preferred_start_time` | TIME | NOT NULL, DEFAULT '09:00' | Earliest preferred study time |
| `preferred_end_time` | TIME | NOT NULL, DEFAULT '21:00' | Latest preferred study time |
| `session_minutes` | INT | NOT NULL, DEFAULT 60 | Default block length |
| `min_session_minutes` | INT | NOT NULL, DEFAULT 30 | Minimum permitted session |
| `max_session_minutes` | INT | NOT NULL, DEFAULT 120 | Maximum permitted session |
| `break_minutes` | INT | NOT NULL, DEFAULT 10 | Enforced break after study |

### `user_preferences`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Preference record ID |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), UNIQUE | Owner user reference |
| `theme` | VARCHAR(10) | NOT NULL, DEFAULT 'system' | 'light', 'dark', 'system' |
| `notifications_enabled` | BOOLEAN | NOT NULL, DEFAULT TRUE | In-app alerts enabled |
| `browser_notifications` | BOOLEAN | NOT NULL, DEFAULT FALSE | Browser push enabled |
| `reminder_lead_minutes` | INT | NOT NULL, DEFAULT 15 | Notification trigger lead time |
| `weekly_summary` | BOOLEAN | NOT NULL, DEFAULT TRUE | Weekly summary telemetry |

### `availability`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Block record ID |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Owner user reference |
| `day_of_week` | INT | NOT NULL | Monday = 0 .. Sunday = 6 |
| `start_time` | TIME | NOT NULL | Unavailability start time |
| `end_time` | TIME | NOT NULL | Unavailability end time |
| `kind` | VARCHAR(20) | NOT NULL, DEFAULT 'unavailable' | 'college', 'personal', 'unavailable' |
| `label` | VARCHAR(120) | NULL | e.g. "Physics Laboratory" |

### `subjects`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Subject identifier |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE) | Owner user reference |
| `name` | VARCHAR(120) | NOT NULL | Subject name |
| `difficulty` | INT | NOT NULL, DEFAULT 3 | 1 (Easy) to 5 (Hard) |
| `priority` | INT | NOT NULL, DEFAULT 3 | 1 (Low) to 5 (High) |
| `color` | VARCHAR(9) | NULL | Hex color tag |
| `target_weekly_hours` | FLOAT | NULL | Weekly target study hours |
| `is_archived` | BOOLEAN | NOT NULL, DEFAULT FALSE | Soft archive flag |

### `topics`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Topic identifier |
| `subject_id` | INT | FOREIGN KEY (subjects.id, CASCADE), INDEX | Parent subject reference |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Denormalized owner ID |
| `name` | VARCHAR(160) | NOT NULL | Chapter / Topic name |
| `estimated_hours` | FLOAT | NOT NULL, DEFAULT 2.0 | Estimated time to master |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'not_started' | 'not_started', 'in_progress', 'completed' |
| `last_studied_at` | DATETIME | NULL | Timestamp of last review |

### `assignments`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Assignment identifier |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Owner user reference |
| `subject_id` | INT | FOREIGN KEY (subjects.id, SET NULL) | Linked subject |
| `title` | VARCHAR(200) | NOT NULL | Task title |
| `description` | TEXT | NULL | Detailed instructions |
| `kind` | VARCHAR(20) | NOT NULL, DEFAULT 'assignment' | 'assignment', 'project', 'presentation' |
| `deadline` | DATETIME | NOT NULL, INDEX | Submission deadline |
| `estimated_hours` | FLOAT | NOT NULL, DEFAULT 2.0 | Estimated hours required |
| `priority` | INT | NOT NULL, DEFAULT 3 | 1 (Low) to 5 (High) |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'pending' | 'pending', 'in_progress', 'completed' |
| `completed_at` | DATETIME | NULL | Timestamp of completion |

### `examinations`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Examination identifier |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Owner user reference |
| `subject_id` | INT | FOREIGN KEY (subjects.id, CASCADE) | Linked subject |
| `title` | VARCHAR(200) | NOT NULL | Exam title |
| `exam_type` | VARCHAR(20) | NOT NULL, DEFAULT 'semester' | 'internal', 'semester', 'practical' |
| `exam_date` | DATETIME | NOT NULL, INDEX | Date and start time of exam |
| `duration_minutes` | INT | NOT NULL, DEFAULT 180 | Duration in minutes |

### `timetables`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Timetable identifier |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Owner user reference |
| `name` | VARCHAR(120) | NOT NULL | Plan name |
| `week_start` | DATE | NOT NULL | Monday start date |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'active' | 'draft', 'active', 'archived' |
| `solver_status` | VARCHAR(30) | NULL | 'OPTIMAL', 'FEASIBLE', 'INFEASIBLE' |
| `objective_value` | FLOAT | NULL | CP-SAT solver objective score |
| `created_at` | DATETIME | NOT NULL | Creation timestamp |

### `study_sessions`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Session identifier |
| `timetable_id` | INT | FOREIGN KEY (timetables.id, CASCADE), INDEX | Parent timetable reference |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Owner user reference |
| `subject_id` | INT | FOREIGN KEY (subjects.id, CASCADE) | Linked subject |
| `topic_id` | INT | FOREIGN KEY (topics.id, SET NULL) | Linked topic |
| `assignment_id` | INT | FOREIGN KEY (assignments.id, SET NULL) | Linked assignment |
| `session_type` | VARCHAR(20) | NOT NULL, DEFAULT 'study' | 'study', 'revision', 'assignment' |
| `start_at` | DATETIME | NOT NULL, INDEX | Start datetime |
| `end_at` | DATETIME | NOT NULL | End datetime |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'planned' | 'planned', 'completed', 'missed', 'rescheduled' |
| `rescheduled_from_id`| INT | FOREIGN KEY (study_sessions.id, SET NULL) | Previous displaced session ID |

### `revision_records`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Revision record ID |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Owner user reference |
| `topic_id` | INT | FOREIGN KEY (topics.id, CASCADE), INDEX | Reviewed topic |
| `studied_at` | DATETIME | NOT NULL | Timestamp review took place |
| `understanding` | INT | NOT NULL | 1 (Very Difficult) .. 5 (Excellent) |
| `repetitions` | INT | NOT NULL, DEFAULT 0 | Consecutive recall count |
| `ease_factor` | FLOAT | NOT NULL, DEFAULT 2.5 | SM-2 Ease Factor (min 1.3) |
| `interval_days` | INT | NOT NULL, DEFAULT 1 | Spacing interval in days |
| `next_revision_at` | DATETIME | NOT NULL, INDEX | Computed next review date |

### `study_logs`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Log identifier |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Owner user reference |
| `session_id` | INT | FOREIGN KEY (study_sessions.id, SET NULL) | Optional session link |
| `subject_id` | INT | FOREIGN KEY (subjects.id, CASCADE) | Linked subject |
| `started_at` | DATETIME | NOT NULL, INDEX | Actual study start time |
| `minutes` | INT | NOT NULL | Actual minutes studied |
| `notes` | TEXT | NULL | Reflection notes |

### `goals`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Goal identifier |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Owner user reference |
| `goal_type` | VARCHAR(20) | NOT NULL | 'daily_hours', 'weekly_hours', 'subject_hours' |
| `target_value` | FLOAT | NOT NULL | Numerical target |
| `subject_id` | INT | FOREIGN KEY (subjects.id, CASCADE) | Optional subject link |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT TRUE | Active goal status |
| `created_at` | DATETIME | NOT NULL | Goal timestamp |

### `notifications`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Notification ID |
| `user_id` | INT | FOREIGN KEY (users.id, CASCADE), INDEX | Recipient user |
| `kind` | VARCHAR(30) | NOT NULL | 'session_start', 'exam_alert', 'missed_session' |
| `title` | VARCHAR(200) | NOT NULL | Notification title |
| `message` | TEXT | NULL | Body content |
| `dedupe_key` | VARCHAR(120) | NOT NULL | Unique deduplication key |
| `created_at` | DATETIME | NOT NULL | Creation timestamp |
| `is_read` | BOOLEAN | NOT NULL, DEFAULT FALSE, INDEX | Read status flag |

*Unique Constraint*: `(user_id, dedupe_key)` guarantees zero duplicate alerts even upon scheduler restarts.

---

## 3. MySQL Production Setup Instructions

1. Install MySQL Server 8.0+ and start the service:
   ```bash
   mysql -u root -p
   ```
2. Create the StudySync database and dedicated user:
   ```sql
   CREATE DATABASE studysync CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'studysync_user'@'localhost' IDENTIFIED BY 'StrongPassword123!';
   GRANT ALL PRIVILEGES ON studysync.* TO 'studysync_user'@'localhost';
   FLUSH PRIVILEGES;
   EXIT;
   ```
3. Update your `.env` file in `backend/`:
   ```ini
   DATABASE_URL=mysql+pymysql://studysync_user:StrongPassword123!@localhost:3306/studysync
   ```
4. On starting Flask, SQLAlchemy will automatically inspect the schema and call `db.create_all()`, generating all tables, indexes, and foreign keys.
