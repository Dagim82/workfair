# WORKFAIR — Logical Database Schema (3NF)
**Course:** INSY2052 - System Analysis and Design | Addis Ababa University  
**Section:** 1 | **Group:** 9 | **Database Architect & Lead:** Dagim Yeneneh (`UGR/0986/17`)  
**Advisor:** Ms. Nuniyat Kifle Abebe  

---

## 1. Conceptual to Relational Mapping Rules
The conceptual Entity-Relationship (ER) model developed in Section 2.2.3 was mapped into a normalized relational model using the following formal transformation rules:
1. **Strong Entities $\rightarrow$ Relations:** Each independent entity (`USERS`, `GROUPS`, `MILESTONES`, `TASKS`, `DELIVERABLES`) maps directly to an independent relational table with a surrogate Primary Key (UUIDv4).
2. **M:N Relationships $\rightarrow$ Associative Relation:** The Many-to-Many relationship between `USERS` and `GROUPS` is resolved via the associative relation `GROUP_MEMBERSHIPS`, allowing students to participate in groups while maintaining clean personal profiles.
3. **1:N Relationships $\rightarrow$ Foreign Key Embedding:** One-to-Many relationships are preserved by placing the Primary Key of the "1" side as a Foreign Key in the "N" child table:
   - `GROUPS (1)` $\to$ `MILESTONES (N)` via `milestones.group_id`
   - `MILESTONES (1)` $\to$ `TASKS (N)` via `tasks.milestone_id`
   - `USERS (1)` $\to$ `TASKS (N)` via `tasks.assigned_to`
   - `TASKS (1)` $\to$ `DELIVERABLES (N)` via `deliverables.task_id`
   - `USERS (1)` $\to$ `DELIVERABLES (N)` via `deliverables.uploaded_by`
4. **Advisory Non-Blocking Reviews:** Instructor feedback is captured as optional fields (`teacher_feedback`, `teacher_reviewed_at`) in `MILESTONES`. Unlike traditional bureaucratic workflows, student milestones do not block or freeze waiting for teacher sign-off.

---

## 2. Relational Schema Representation (Third Normal Form)

```text
USERS (
    user_id [PK], 
    student_id [UNIQUE], 
    full_name, 
    email [UNIQUE], 
    role, 
    password_hash, 
    avatar_url, 
    created_at, 
    updated_at
)

GROUPS (
    group_id [PK], 
    group_name [UNIQUE], 
    section, 
    project_title, 
    repository_url, 
    created_at, 
    updated_at
)

GROUP_MEMBERSHIPS (
    membership_id [PK], 
    group_id [FK -> GROUPS.group_id ON DELETE CASCADE], 
    user_id [FK -> USERS.user_id ON DELETE CASCADE], 
    member_role, 
    joined_at,
    UNIQUE(group_id, user_id)
)

MILESTONES (
    milestone_id [PK], 
    group_id [FK -> GROUPS.group_id ON DELETE CASCADE], 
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
    milestone_id [FK -> MILESTONES.milestone_id ON DELETE CASCADE], 
    title, 
    description, 
    assigned_to [FK -> USERS.user_id ON DELETE SET NULL], 
    status, 
    priority, 
    due_date, 
    completed_at, 
    created_at, 
    updated_at
)

DELIVERABLES (
    deliverable_id [PK], 
    task_id [FK -> TASKS.task_id ON DELETE CASCADE], 
    uploaded_by [FK -> USERS.user_id ON DELETE RESTRICT], 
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
    task_id [FK -> TASKS.task_id ON DELETE CASCADE], 
    user_id [FK -> USERS.user_id ON DELETE CASCADE], 
    action_type, 
    points, 
    details, 
    logged_at
)
```

---

## 3. Normalization Proof

### First Normal Form (1NF)
- All attributes contain single atomic values (no nested lists, no arrays, no comma-separated text values).
- Each record is uniquely identifiable by its surrogate Primary Key (`UUID`).
- Repeating groups (e.g. multiple team members per group, multiple files per task) are separated into dedicated relations (`group_memberships`, `deliverables`).

### Second Normal Form (2NF)
- The schema satisfies 1NF.
- There are no partial functional dependencies on composite candidate keys.
- In `group_memberships`, user attributes (such as `full_name` or `email`) reside strictly in `users`, depending only on `user_id`.

### Third Normal Form (3NF)
- The schema satisfies 2NF.
- There are no transitive functional dependencies ($X \to Y \to Z$ where $Y$ and $Z$ are non-prime attributes).
- For example:
  - `tasks` references `milestone_id`, not `group_id` directly, avoiding duplicate transitive storage of group metadata.
  - `deliverables` references `task_id`, maintaining normalization without duplicating milestone or group titles.
- The schema is demonstrably free from insertion, update, and deletion anomalies.
