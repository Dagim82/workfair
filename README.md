# WORKFAIR (MilestoneGuard) 🎓
### Academic SDLC Management and Governance Platform
**Course:** INSY2052 - System Analysis and Design  
**Institution:** Addis Ababa University (AAU) — School of Information Science  
**Section:** 1 | **Group:** 9 | **Semester:** Semester I, 2026/2027  
**Advisor:** Ms. Nuniyat Kifle Abebe  

---

## 📌 Project Overview
**WORKFAIR** is a web-based academic Software Development Life Cycle (SDLC) governance platform designed to eliminate project free-riding, deadline chaos, and unfair group grading in university coursework. 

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

Designed by **Dagim Yeneneh**, normalized to **Third Normal Form (3NF)** with zero data anomalies.

### Relationship Model & Cardinality (1 Group : Many Students)
- One Group has **Many Students** ($1:N$).
- Each Student belongs to exactly **One Group** ($1:1$).
- Handled via `users.group_id UUID REFERENCES groups(group_id)` with an `is_leader` boolean flag.

```text
GROUPS (group_id [PK], group_name [UNIQUE], section, project_title, repository_url, created_at, updated_at)
USERS (user_id [PK], group_id* [FK -> GROUPS], student_id [UNIQUE], full_name, email [UNIQUE], role, is_leader, password_hash, created_at)
MILESTONES (milestone_id [PK], group_id* [FK -> GROUPS], milestone_number, title, due_date, status, teacher_feedback, created_at)
TASKS (task_id [PK], milestone_id* [FK -> MILESTONES], title, description, assigned_to* [FK -> USERS], status, priority, due_date, completed_at)
DELIVERABLES (deliverable_id [PK], task_id* [FK -> TASKS], uploaded_by* [FK -> USERS], deliverable_type, file_name, file_url, git_commit_hash, uploaded_at)
CONTRIBUTION_LOGS (log_id [PK], task_id* [FK -> TASKS], user_id* [FK -> USERS], action_type, points, details, logged_at)
```

Full documentation and diagrams:
- 📊 **[Complete Section 3.1 Database Design (Markdown)](SECTION_3_1_DATABASE_DESIGN.md)**
- 🖼️ **[Entity-Relationship Diagram (300 DPI)](database/er_diagram.png)**
- 💻 **[PostgreSQL 16 Executable DDL Script](database/schema.sql)**

---

## 🛠️ Engineering & Git Workflow (GitHub Only)

Our team strictly adheres to GitHub for engineering collaboration:
1. **GitHub Issues:** Every milestone task is created as an Issue and assigned to the responsible student.
2. **Branching Strategy:**
   - `main`: Production-ready, reviewed documents and code.
   - `feature/<student-name>-<section>`: Personal working branch (e.g., `feature/ammar-survey`, `feature/elilta-screens`).
3. **Pull Requests:** Direct pushes to `main` are restricted. All contributions require a Pull Request reviewed by Dagim before merging.

---

## 🚀 Running the Database Locally

```bash
docker run --name workfair-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=workfair -p 5432:5432 -d postgres:16-alpine
psql -h localhost -U postgres -d workfair -f database/schema.sql
```

---

## 📂 Deliverables & Presentation Resources
- 📄 [SDS Section 3.1: Database Design (PDF)](docs/WORKFAIR_Database_Design_Section_3.1.pdf)
- 📄 [SDS Section 3.1: Database Design (Word .docx)](docs/WORKFAIR_Database_Design_Section_3.1.docx)
- 📝 [Monday Simple Task Sheet (PDF)](docs/WORKFAIR_Monday_Simple_Tasks.pdf)
- 🎙️ [Monday Presentation Slide 8 Cheat Sheet](docs/Monday_Presentation_Slide8_CheatSheet.md)

---
*Created and maintained by Dagim Yeneneh for Addis Ababa University INSY2052.*
