# WORKFAIR — Physical Data Dictionary (PostgreSQL 16)
**Section 3.1.2: Physical Database Design**  
**Course:** INSY2052 (System Analysis & Design) | Addis Ababa University  
**Student:** Dagim Yeneneh (`UGR/0986/17`) | Section 1, Group 9  

---

### Table 1: `users`
Stores user authentication credentials, identity information, and role privileges.

| Column | Physical Type | Nullable | Key / Constraint | Default | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `user_id` | `UUID` | No | PK | `gen_random_uuid()` | Unique primary surrogate key |
| `student_id` | `VARCHAR(30)` | Yes | UNIQUE | NULL | AAU Student ID (e.g. UGR/0986/17); NULL for instructors |
| `full_name` | `VARCHAR(120)` | No | - | - | Full legal name |
| `email` | `VARCHAR(255)` | No | UNIQUE, Regex Check | - | Institutional email address |
| `role` | `VARCHAR(20)` | No | CHECK ('student','instructor','admin') | `'student'` | System authorization level |
| `password_hash` | `VARCHAR(255)` | No | - | - | Bcrypt hashed salted password |
| `avatar_url` | `VARCHAR(500)` | Yes | - | NULL | Profile image storage URL |
| `created_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Timestamp record was created |
| `updated_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Timestamp record was last modified |

---

### Table 2: `groups`
Stores academic project teams formed within course sections.

| Column | Physical Type | Nullable | Key / Constraint | Default | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `group_id` | `UUID` | No | PK | `gen_random_uuid()` | Unique primary surrogate key |
| `group_name` | `VARCHAR(80)` | No | UNIQUE | - | Team identifier (e.g. "Group 9") |
| `section` | `VARCHAR(20)` | No | - | `'Section 1'` | Class section label |
| `project_title` | `VARCHAR(200)` | No | - | - | Approved project title |
| `repository_url`| `VARCHAR(255)` | Yes | - | NULL | Connected GitHub repository URL |
| `created_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Modification timestamp |

---

### Table 3: `group_memberships`
Associative table tracking student enrollment and team roles.

| Column | Physical Type | Nullable | Key / Constraint | Default | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `membership_id` | `UUID` | No | PK | `gen_random_uuid()` | Unique primary surrogate key |
| `group_id` | `UUID` | No | FK $\to$ `groups.group_id` (CASCADE) | - | Associated project group |
| `user_id` | `UUID` | No | FK $\to$ `users.user_id` (CASCADE) | - | Associated student |
| `member_role` | `VARCHAR(20)` | No | CHECK ('leader','member','advisor') | `'member'` | Role within team |
| `joined_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Date joined group |

*Note: Enforces composite UNIQUE constraint on `(group_id, user_id)`.*

---

### Table 4: `milestones`
Sequential project lifecycle stages (Proposal, SRS, SDS, Implementation, Final).

| Column | Physical Type | Nullable | Key / Constraint | Default | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `milestone_id` | `UUID` | No | PK | `gen_random_uuid()` | Unique primary surrogate key |
| `group_id` | `UUID` | No | FK $\to$ `groups.group_id` (CASCADE) | - | Associated project group |
| `milestone_number`| `SMALLINT`| No | CHECK (> 0) | - | Phase sequence index (1, 2, 3...) |
| `title` | `VARCHAR(120)` | No | - | - | Stage name (e.g. "SRS & SDS") |
| `description` | `TEXT` | Yes | - | NULL | Stage instructions and goals |
| `due_date` | `TIMESTAMPTZ` | No | - | - | Submission deadline |
| `status` | `VARCHAR(20)` | No | CHECK ('todo','in_progress','completed','delayed') | `'todo'` | Current milestone status |
| `teacher_feedback`| `TEXT` | Yes | - | NULL | Optional non-blocking teacher notes |
| `teacher_reviewed_at`| `TIMESTAMPTZ` | Yes | - | NULL | Timestamp teacher reviewed |
| `created_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Modification timestamp |

---

### Table 5: `tasks`
Granular tasks assigned to individual students.

| Column | Physical Type | Nullable | Key / Constraint | Default | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `task_id` | `UUID` | No | PK | `gen_random_uuid()` | Unique primary surrogate key |
| `milestone_id` | `UUID` | No | FK $\to$ `milestones.milestone_id` (CASCADE) | - | Parent milestone stage |
| `title` | `VARCHAR(150)` | No | - | - | Task title |
| `description` | `TEXT` | Yes | - | NULL | Detailed specifications |
| `assigned_to` | `UUID` | Yes | FK $\to$ `users.user_id` (SET NULL) | NULL | Assigned student member |
| `status` | `VARCHAR(20)` | No | CHECK ('todo','in_progress','completed','delayed') | `'todo'` | Execution status |
| `priority` | `VARCHAR(15)` | No | CHECK ('low','medium','high','critical') | `'medium'` | Task urgency level |
| `due_date` | `TIMESTAMPTZ` | No | - | - | Deadline for this task |
| `completed_at` | `TIMESTAMPTZ` | Yes | - | NULL | Actual completion timestamp |
| `created_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Modification timestamp |

---

### Table 6: `deliverables`
Tangible proof submitted for task completion (files, Git commits, diagrams).

| Column | Physical Type | Nullable | Key / Constraint | Default | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `deliverable_id`| `UUID` | No | PK | `gen_random_uuid()` | Unique primary surrogate key |
| `task_id` | `UUID` | No | FK $\to$ `tasks.task_id` (CASCADE) | - | Associated task |
| `uploaded_by` | `UUID` | No | FK $\to$ `users.user_id` (RESTRICT) | - | Student submitter |
| `deliverable_type`| `VARCHAR(30)` | No | CHECK ('doc','code','diagram','archive','link') | - | Artifact category |
| `file_name` | `VARCHAR(255)` | No | - | - | File or document name |
| `file_url` | `VARCHAR(500)` | No | - | - | Cloud or local file URL |
| `file_size_bytes`| `BIGINT` | Yes | - | NULL | File size in bytes |
| `git_commit_hash`| `VARCHAR(40)` | Yes | - | NULL | 40-char SHA-1 Git commit proof |
| `git_branch` | `VARCHAR(100)` | Yes | - | NULL | Working Git branch name |
| `uploaded_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Submission timestamp |

---

### Table 7: `contribution_logs`
Tamper-evident audit trail for computing fair individual contribution scores.

| Column | Physical Type | Nullable | Key / Constraint | Default | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `log_id` | `UUID` | No | PK | `gen_random_uuid()` | Unique primary surrogate key |
| `task_id` | `UUID` | Yes | FK $\to$ `tasks.task_id` (CASCADE) | NULL | Related task |
| `user_id` | `UUID` | No | FK $\to$ `users.user_id` (CASCADE) | - | Student member |
| `action_type` | `VARCHAR(40)` | No | - | - | Action tag (e.g. TASK_COMPLETED) |
| `points` | `INTEGER` | No | - | 10 | Contribution weight points |
| `details` | `JSONB` | Yes | - | NULL | Structured audit payload |
| `logged_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Timestamp event was logged |
