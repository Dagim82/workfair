# Monday Presentation Cheat Sheet — Slide 8: Database Design
**Presenter:** Dagim Yeneneh (`UGR/0986/17`) | Section 1, Group 9  
**Course:** INSY2052 - System Analysis and Design | Addis Ababa University  
**Advisor:** Ms. Nuniyat Kifle Abebe  
**Topic:** 3.1 Database Design (Logical & Physical DB)  
**Target Duration:** 90 Seconds  

---

### What to Display on Slide 8
- **Title:** `3.1 Database Design: Logical Schema & Physical Tables`
- **Visuals:**
  - The 5 core table boxes: `USERS`, `GROUPS`, `MILESTONES`, `TASKS`, `DELIVERABLES`
  - Relationship arrows with PK $\to$ FK indicators
  - Key bullet points on 3NF Normalization and PostgreSQL 16 implementation

---

### Word-for-Word 90-Second Speaking Script

#### 1. Introduction (15 Seconds)
> *"Good morning Ms. Nuniyat and classmates. I am Dagim Yeneneh, and I will be walking you through Section 3.1: Database Design for our project, WORKFAIR."*

#### 2. Logical Design & Normalization (30 Seconds)
> *"For our logical database design, we translated the conceptual ER diagram into a fully normalized relational schema in Third Normal Form (3NF). We eliminated repeating groups and transitive dependencies across 5 core entities: USERS, GROUPS, MILESTONES, TASKS, and DELIVERABLES. This ensures zero data anomalies and maintains referential integrity across all team workflows."*

#### 3. Key Innovation: Real Work Proof & Non-Blocking Reviews (30 Seconds)
> *"Two key innovations in our database design solve the free-riding and bottleneck problem:
> First, every task requires tangible proof in the DELIVERABLES table—either an uploaded document or a verified Git commit hash—creating transparent individual accountability.
> Second, teacher feedback is modeled as an optional advisory feature in the MILESTONES table. This allows students to receive guidance from the instructor without freezing or blocking their progress."*

#### 4. Physical Implementation & Wrap-Up (15 Seconds)
> *"For the physical database, we chose PostgreSQL 16 with UUID primary keys for security and B-tree indexes on foreign keys to ensure sub-10ms query speeds. Our complete DDL schema is already tested and version-controlled on GitHub. Thank you, and I now hand over to Elilta for Interface Design."*

---

### 3 Questions Ms. Nuniyat Might Ask & Exact Answers

1. **Q: Why did you use UUIDs instead of auto-incrementing integers (1, 2, 3)?**
   - **Answer:** *"UUIDs prevent enumeration attacks, allow decentralized record creation, and make it secure to share direct task or milestone links in URLs without exposing database internal counts."*

2. **Q: Why is teacher review optional and not a mandatory blocking step?**
   - **Answer:** *"In academic project courses, teachers often have 10 to 15 groups. If teacher approval was a mandatory blocker before moving to the next milestone, an entire group could get delayed waiting for review. Making it advisory allows continuous student momentum while still providing instructor oversight."*

3. **Q: How does the database guarantee that a student actually did the work?**
   - **Answer:** *"The DELIVERABLES table links each task directly to the submitter's user ID, upload timestamp, and cryptographic Git commit hash, preventing someone from claiming someone else's work at the last minute."*
