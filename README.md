# WORKFAIR (MilestoneGuard) 🎓
### Academic SDLC Management and Governance Platform
**Course:** INSY2052 - System Analysis and Design  
**Institution:** Addis Ababa University (AAU) — School of Information Science  
**Section:** 1 | **Group:** 9 | **Semester:** Semester I, 2026/2027  
**Advisor:** Ms. Nuniyat Kifle Abebe  

---

## 📌 Project Overview
**WORKFAIR** is a web-based academic Software Development Life Cycle (SDLC) governance platform designed to eliminate project free-riding, deadline chaos, and unfair group grading in university coursework. 

Unlike conventional tools (like Telegram or Google Drive) which bury deliverables and lack accountability, WORKFAIR provides:
1. **Granular Milestone Pacing:** Step-by-step deliverable decomposition ensuring continuous student momentum.
2. **Proof-of-Work Verification:** Tasks require tangible artifacts—such as uploaded design documents or cryptographic Git commit hashes—preventing last-minute credit claiming.
3. **Transparent Individual Contribution Index:** Automated, objective tracking of individual effort for fair grading.
4. **Non-Blocking Teacher Review:** Instructor feedback is structured as an optional advisory feature that guides students without bottlenecking their project progress.

---

## 👥 Group 9 Roster & Role Assignments

| Student Name | Student ID | Teacher Guideline Section | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| **Dagim Yeneneh** *(Lead)* | `UGR/0986/17` | **3.1 Database Design** | Logical & Physical DB design, PostgreSQL DDL, Git repo management |
| **Dawit Nigussie** | `UGR/1042/17` | **2.1.1 & 2.1.2 Existing System** | Current system overview, pain points, literature references |
| **Ammar Fethi** | `UGR/1105/17` | **2.1.2 & 2.2.3.1 Survey & Entities** | Survey statistical data, identifying entity types & attributes |
| **Abigia Getu** | `UGR/0812/17` | **2.1.3 Requirements Definition** | Functional (FR-01 to FR-06) & Non-functional requirements |
| **Blen Tsegaye** | `UGR/0954/17` | **2.2.1 & 2.2.3.2 DFD & ER Modeling**| Context DFD, Logical DFD Level 1, Entity-Relationship Diagram |
| **Meles Dejene** | `UGR/1230/17` | **2.2.2 Logic Modeling** | Decision Table, Decision Tree for task bottlenecks |
| **Elilta Workineh** | `UGR/0778/17` | **3.2 Interface Design** | Figma UI mockups: Task creation, file upload, student board, teacher grid |

---

## 🗄️ Database Architecture (SDS Section 3.1)

The database is designed by **Dagim Yeneneh** and is fully normalized into **Third Normal Form (3NF)** with zero data anomalies.

### Logical Relational Schema
```text
USERS (user_id [PK], student_id, full_name, email, role, password_hash, created_at)
GROUPS (group_id [PK], group_name, section, project_title, repository_url, created_at)
GROUP_MEMBERSHIPS (membership_id [PK], group_id* [FK], user_id* [FK], member_role, joined_at)
MILESTONES (milestone_id [PK], group_id* [FK], milestone_number, title, due_date, status, teacher_feedback, created_at)
TASKS (task_id [PK], milestone_id* [FK], title, description, assigned_to* [FK], status, priority, due_date, completed_at)
DELIVERABLES (deliverable_id [PK], task_id* [FK], uploaded_by* [FK], deliverable_type, file_name, file_url, git_commit_hash, uploaded_at)
CONTRIBUTION_LOGS (log_id [PK], task_id* [FK], user_id* [FK], action_type, points, details, logged_at)
```

### Key Design Highlights
- **Target RDBMS:** PostgreSQL 16
- **Primary Keys:** Cryptographic UUIDv4 (`gen_random_uuid()`) for decentralized security and clean URLs.
- **Verification Integrity:** `deliverables` records 40-character Git SHA-1 hashes linking student commits to specific project tasks.
- **High Performance:** Targeted B-Tree indexes on foreign keys (`milestone_id`, `assigned_to`, `group_id`) guarantee sub-10ms queries.

Full technical documentation:
- 📖 [Logical Schema Documentation](database/logical_schema.md)
- 📊 [Physical Data Dictionary](database/data_dictionary.md)
- 💻 [Executable PostgreSQL DDL Script](database/schema.sql)

---

## 🛠️ Engineering & Git Workflow (GitHub Only)

Our team strictly adheres to GitHub for engineering collaboration:
1. **GitHub Issues:** Every milestone task from the teacher guideline is created as an Issue and assigned to the responsible student.
2. **Branching Strategy:**
   - `main`: Production-ready, reviewed documents and code.
   - `feature/<student-name>-<section>`: Personal working branch (e.g., `feature/ammar-survey`, `feature/elilta-screens`).
3. **Pull Requests:** Direct pushes to `main` are restricted. All contributions require a Pull Request reviewed by Dagim before merging.
4. **Commit Convention:**
   - `docs:` for documentation and diagram updates.
   - `feat:` for schema or feature code additions.
   - `fix:` for corrections to specifications or bugs.

---

## 🚀 Running the Database Locally

### Option A: Using Docker
```bash
docker run --name workfair-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=workfair -p 5432:5432 -d postgres:16-alpine
psql -h localhost -U postgres -d workfair -f database/schema.sql
```

### Option B: Using Local PostgreSQL
```bash
psql -U postgres -d workfair_db -f database/schema.sql
```

---

## 📂 Deliverables & Presentation Resources
- 📄 [SDS Section 3.1: Database Design (PDF)](docs/WORKFAIR_Database_Design_Section_3.1.pdf)
- 📝 [Monday Simple Task Sheet (PDF)](docs/WORKFAIR_Monday_Simple_Tasks.pdf)
- 🎙️ [Monday Presentation Slide 8 Cheat Sheet](docs/Monday_Presentation_Slide8_CheatSheet.md)

---
*Created and maintained by Dagim Yeneneh for Addis Ababa University INSY2052.*
