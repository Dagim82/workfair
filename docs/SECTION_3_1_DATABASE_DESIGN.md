# Section 3.1: Database Design (WORKFAIR)
**Course:** INSY2052 - System Analysis and Design | Addis Ababa University  
**Section:** 1 | **Group:** 9 | **Database Architect & Lead:** Dagim Yeneneh (`UGR/0986/17`)  
**Advisor:** Ms. Nuniyat Kifle Abebe  

---

## 1. Cardinality & Relationship Model (1 Group to Many Students)

- **Rule:** One Group contains many Students ($1:N$). Each Student belongs to exactly **one** Group ($1:1$ inverse).
- **Relational Implementation:** The foreign key `group_id` is placed directly in the `users` table (`users.group_id UUID REFERENCES groups(group_id)`).
- **Leadership Flag:** A boolean flag `users.is_leader` designates the student team leader.
- **Instructors / Admins:** Set `group_id = NULL`.

```text
+-----------------------+                    +------------------------------------+
|        GROUPS         | 1                N |               USERS                |
|-----------------------|--------------------|------------------------------------|
| PK  group_id          |                    | PK  user_id                        |
|     group_name (UK)   |                    | FK  group_id (1 student = 1 group) |
|     section           |                    |     student_id (UK)                |
|     project_title     |                    |     full_name                      |
|     repository_url    |                    |     email (UK)                     |
|     created_at        |                    |     role ('student'/'instructor')  |
|                       |                    |     is_leader (BOOLEAN)            |
+-----------------------+                    +------------------------------------+
```

---

## 2. Entity-Relationship (ER) Diagram

### 2.1 Visual Diagram
![WORKFAIR Entity-Relationship Diagram](database/er_diagram.png)

### 2.2 Mermaid Specification
```mermaid
erDiagram
    GROUPS ||--|{ USERS : "has members (1:N)"
    GROUPS ||--|{ MILESTONES : "tracks stages (1:N)"
    MILESTONES ||--|{ TASKS : "contains work (1:N)"
    USERS ||--o{ TASKS : "assigned to (1:N)"
    TASKS ||--|{ DELIVERABLES : "has proof artifacts (1:N)"
    USERS ||--|{ DELIVERABLES : "submits artifacts (1:N)"
    TASKS ||--o{ CONTRIBUTION_LOGS : "logs events (1:N)"
    USERS ||--o{ CONTRIBUTION_LOGS : "earns points (1:N)"

    GROUPS {
        UUID group_id PK
        VARCHAR group_name UK
        VARCHAR section
        VARCHAR project_title
        VARCHAR repository_url
        TIMESTAMPTZ created_at
    }

    USERS {
        UUID user_id PK
        UUID group_id FK "1 student belongs to 1 group"
        VARCHAR student_id UK
        VARCHAR full_name
        VARCHAR email UK
        VARCHAR role
        BOOLEAN is_leader
        VARCHAR password_hash
        TIMESTAMPTZ created_at
    }

    MILESTONES {
        UUID milestone_id PK
        UUID group_id FK
        SMALLINT milestone_number
        VARCHAR title
        TEXT description
        TIMESTAMPTZ due_date
        VARCHAR status
        TEXT teacher_feedback "Optional advisory notes"
        TIMESTAMPTZ created_at
    }

    TASKS {
        UUID task_id PK
        UUID milestone_id FK
        UUID assigned_to FK
        VARCHAR title
        TEXT description
        VARCHAR status
        VARCHAR priority
        TIMESTAMPTZ due_date
        TIMESTAMPTZ completed_at
    }

    DELIVERABLES {
        UUID deliverable_id PK
        UUID task_id FK
        UUID uploaded_by FK
        VARCHAR deliverable_type
        VARCHAR file_name
        VARCHAR file_url
        VARCHAR git_commit_hash "40-char SHA-1 proof"
        TIMESTAMPTZ uploaded_at
    }

    CONTRIBUTION_LOGS {
        UUID log_id PK
        UUID task_id FK
        UUID user_id FK
        VARCHAR action_type
        INTEGER points
        JSONB details
        TIMESTAMPTZ logged_at
    }
```

---

## 3. 3.1.1 Logical Database Design (in 3NF)

### 3.1 Relational Schema
```text
GROUPS (
    group_id [PK], 
    group_name [UNIQUE], 
    section, 
    project_title, 
    repository_url, 
    created_at, 
    updated_at
)

USERS (
    user_id [PK], 
    group_id* [FK -> GROUPS.group_id ON DELETE SET NULL], 
    student_id [UNIQUE], 
    full_name, 
    email [UNIQUE], 
    role, 
    is_leader, 
    password_hash, 
    avatar_url, 
    created_at, 
    updated_at
)

MILESTONES (
    milestone_id [PK], 
    group_id* [FK -> GROUPS.group_id ON DELETE CASCADE], 
    milestone_number, 
    title, 
    description, 
    due_date, 
    status, 
    teacher_feedback, 
    teacher_reviewed_at, 
    created_at, 
    updated_at,
    UNIQUE(group_id, milestone_number)
)

TASKS (
    task_id [PK], 
    milestone_id* [FK -> MILESTONES.milestone_id ON DELETE CASCADE], 
    title, 
    description, 
    assigned_to* [FK -> USERS.user_id ON DELETE SET NULL], 
    status, 
    priority, 
    due_date, 
    completed_at, 
    created_at, 
    updated_at
)

DELIVERABLES (
    deliverable_id [PK], 
    task_id* [FK -> TASKS.task_id ON DELETE CASCADE], 
    uploaded_by* [FK -> USERS.user_id ON DELETE RESTRICT], 
    deliverable_type, 
    file_name, 
    file_url, 
    file_size_bytes, 
    git_commit_hash, 
    git_branch, 
    uploaded_at
)

CONTRIBUTION_LOGS (
    log_id [PK], 
    task_id* [FK -> TASKS.task_id ON DELETE CASCADE], 
    user_id* [FK -> USERS.user_id ON DELETE CASCADE], 
    action_type, 
    points, 
    details, 
    logged_at
)
```

### 3.2 Normalization Analysis
- **1NF:** All attributes contain indivisible, atomic values. Repeating groups (deliverable files, milestone tasks) are extracted into distinct child relations.
- **2NF:** Every non-key attribute is fully functionally dependent on the entire primary key. No partial dependencies exist on any composite candidate keys.
- **3NF:** No non-key attribute depends transitively on a primary key ($X \to Y \to Z$). `group_name` resides strictly in `GROUPS`. `full_name` resides strictly in `USERS`. Tasks reference `milestone_id` without duplicating group attributes.
- **Integrity Constraints:**
  - *Entity Integrity:* Primary keys are surrogate UUIDs (`gen_random_uuid()`) enforced as `PRIMARY KEY`.
  - *Referential Integrity:* `tasks.milestone_id` CASCADE deletes on milestone removal; `tasks.assigned_to` SET NULL on user removal; `deliverables.uploaded_by` RESTRICTs user deletion while audit proof exists.
  - *Domain Integrity:* `role IN ('student', 'instructor', 'admin')`; `status IN ('todo', 'in_progress', 'completed', 'delayed')`; `deliverable_type IN ('doc', 'code', 'diagram', 'archive', 'link')`.

---

## 4. 3.1.2 Physical Database Design (PostgreSQL 16)

### Table 1: `groups`
| Column Name | Physical Data Type | Nullable | Key / Constraint | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `group_id` | `UUID` | No | PK | `gen_random_uuid()` | Primary surrogate key |
| `group_name` | `VARCHAR(80)` | No | UNIQUE | - | Team identifier (e.g. 'Group 9') |
| `section` | `VARCHAR(20)` | No | - | `'Section 1'` | Class section identifier |
| `project_title` | `VARCHAR(200)` | No | - | - | Approved project title |
| `repository_url` | `VARCHAR(255)` | Yes | - | NULL | Connected GitHub repository URL |
| `created_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Timestamp record was created |
| `updated_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Timestamp record was updated |

---

### Table 2: `users`
| Column Name | Physical Data Type | Nullable | Key / Constraint | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `user_id` | `UUID` | No | PK | `gen_random_uuid()` | Primary surrogate key |
| `group_id` | `UUID` | Yes | FK $\to$ `groups.group_id` (SET NULL) | NULL | 1 student belongs to 1 group |
| `student_id` | `VARCHAR(30)` | Yes | UNIQUE | NULL | AAU Student ID (e.g. 'UGR/0986/17') |
| `full_name` | `VARCHAR(120)` | No | - | - | Full legal name |
| `email` | `VARCHAR(255)` | No | UNIQUE, Regex Check | - | Institutional email address |
| `role` | `VARCHAR(20)` | No | CHECK ('student','instructor','admin')| `'student'` | System role |
| `is_leader` | `BOOLEAN` | No | - | `FALSE` | Team leader indicator |
| `password_hash` | `VARCHAR(255)` | No | - | - | Bcrypt hashed salted password |
| `avatar_url` | `VARCHAR(500)` | Yes | - | NULL | Profile image storage URL |
| `created_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Account creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Last account update timestamp |

---

### Table 3: `milestones`
| Column Name | Physical Data Type | Nullable | Key / Constraint | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `milestone_id` | `UUID` | No | PK | `gen_random_uuid()` | Primary surrogate key |
| `group_id` | `UUID` | No | FK $\to$ `groups.group_id` (CASCADE) | - | Associated project group |
| `milestone_number`| `SMALLINT` | No | CHECK (> 0) | - | Phase order (1, 2, 3...) |
| `title` | `VARCHAR(120)` | No | - | - | Milestone title (e.g. 'SRS & SDS') |
| `description` | `TEXT` | Yes | - | NULL | Phase requirements |
| `due_date` | `TIMESTAMPTZ` | No | - | - | Target deadline |
| `status` | `VARCHAR(20)` | No | CHECK ('todo','in_progress','completed','delayed')| `'todo'` | Milestone status |
| `teacher_feedback`| `TEXT` | Yes | - | NULL | Optional non-blocking teacher notes |
| `teacher_reviewed_at`| `TIMESTAMPTZ`| Yes | - | NULL | Teacher review timestamp |
| `created_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Milestone creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Milestone update timestamp |

---

### Table 4: `tasks`
| Column Name | Physical Data Type | Nullable | Key / Constraint | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `task_id` | `UUID` | No | PK | `gen_random_uuid()` | Primary surrogate key |
| `milestone_id` | `UUID` | No | FK $\to$ `milestones.milestone_id` (CASCADE)| - | Parent milestone stage |
| `title` | `VARCHAR(150)` | No | - | - | Task title |
| `description` | `TEXT` | Yes | - | NULL | Work specification |
| `assigned_to` | `UUID` | Yes | FK $\to$ `users.user_id` (SET NULL) | NULL | Assigned student member |
| `status` | `VARCHAR(20)` | No | CHECK ('todo','in_progress','completed','delayed')| `'todo'` | Task progress state |
| `priority` | `VARCHAR(15)` | No | CHECK ('low','medium','high','critical') | `'medium'` | Urgency level |
| `due_date` | `TIMESTAMPTZ` | No | - | - | Task completion deadline |
| `completed_at` | `TIMESTAMPTZ` | Yes | - | NULL | Timestamp task was completed |
| `created_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Task creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Task update timestamp |

---

### Table 5: `deliverables`
| Column Name | Physical Data Type | Nullable | Key / Constraint | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `deliverable_id`| `UUID` | No | PK | `gen_random_uuid()` | Primary surrogate key |
| `task_id` | `UUID` | No | FK $\to$ `tasks.task_id` (CASCADE) | - | Related task item |
| `uploaded_by` | `UUID` | No | FK $\to$ `users.user_id` (RESTRICT) | - | Submitting student |
| `deliverable_type`| `VARCHAR(30)` | No | CHECK ('doc','code','diagram','archive','link')| - | Artifact type |
| `file_name` | `VARCHAR(255)` | No | - | - | Original uploaded file name |
| `file_url` | `VARCHAR(500)` | No | - | - | Local or cloud file storage path |
| `file_size_bytes`| `BIGINT` | Yes | - | NULL | File size in bytes |
| `git_commit_hash`| `VARCHAR(40)` | Yes | - | NULL | 40-char SHA-1 Git commit hash |
| `git_branch` | `VARCHAR(100)` | Yes | - | NULL | Git branch name |
| `uploaded_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Timestamp proof was submitted |

---

### Table 6: `contribution_logs`
| Column Name | Physical Data Type | Nullable | Key / Constraint | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `log_id` | `UUID` | No | PK | `gen_random_uuid()` | Primary surrogate key |
| `task_id` | `UUID` | Yes | FK $\to$ `tasks.task_id` (CASCADE) | NULL | Associated task item |
| `user_id` | `UUID` | No | FK $\to$ `users.user_id` (CASCADE) | - | Target student member |
| `action_type` | `VARCHAR(40)` | No | - | - | Action tag (e.g. TASK_COMPLETED)|
| `points` | `INTEGER` | No | - | 10 | Contribution weight points |
| `details` | `JSONB` | Yes | - | NULL | Structured audit payload |
| `logged_at` | `TIMESTAMPTZ` | No | - | `NOW()` | Event timestamp |

---

## 5. Indexing Strategy
```sql
CREATE INDEX idx_users_group_id ON users(group_id);
CREATE INDEX idx_tasks_milestone_id ON tasks(milestone_id);
CREATE INDEX idx_tasks_assigned_to ON tasks(assigned_to);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_milestones_group_id ON milestones(group_id);
CREATE INDEX idx_deliverables_task_id ON deliverables(task_id);
CREATE INDEX idx_deliverables_uploaded_by ON deliverables(uploaded_by);
CREATE INDEX idx_contribution_user_id ON contribution_logs(user_id);
```

---

## 6. Analytical SQL Views
```sql
-- 1. Group Progress View
CREATE OR REPLACE VIEW v_group_progress AS
SELECT 
    g.group_id,
    g.group_name,
    g.section,
    g.project_title,
    COUNT(t.task_id) AS total_tasks,
    COUNT(CASE WHEN t.status = 'completed' THEN 1 END) AS completed_tasks,
    COUNT(CASE WHEN t.status = 'delayed' THEN 1 END) AS delayed_tasks,
    ROUND(
        CASE WHEN COUNT(t.task_id) > 0 
             THEN (COUNT(CASE WHEN t.status = 'completed' THEN 1 END)::NUMERIC / COUNT(t.task_id)::NUMERIC) * 100 
             ELSE 0 
        END, 1
    ) AS progress_percentage
FROM groups g
LEFT JOIN milestones m ON g.group_id = m.group_id
LEFT JOIN tasks t ON m.milestone_id = t.milestone_id
GROUP BY g.group_id, g.group_name, g.section, g.project_title;

-- 2. Student Contribution Summary View
CREATE OR REPLACE VIEW v_student_contributions AS
SELECT 
    u.user_id,
    u.student_id,
    u.full_name,
    u.is_leader,
    g.group_name,
    COUNT(t.task_id) AS assigned_tasks,
    COUNT(CASE WHEN t.status = 'completed' THEN 1 END) AS finished_tasks,
    COUNT(d.deliverable_id) AS verified_deliverables,
    COALESCE(SUM(cl.points), 0) AS total_contribution_points
FROM users u
LEFT JOIN groups g ON u.group_id = g.group_id
LEFT JOIN tasks t ON u.user_id = t.assigned_to
LEFT JOIN deliverables d ON t.task_id = d.task_id AND d.uploaded_by = u.user_id
LEFT JOIN contribution_logs cl ON u.user_id = cl.user_id
WHERE u.role = 'student'
GROUP BY u.user_id, u.student_id, u.full_name, u.is_leader, g.group_name;
```
