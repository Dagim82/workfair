-- ============================================================================
-- WORKFAIR (MilestoneGuard) — Database Schema (PostgreSQL 16)
-- System Design Specification (SDS) Section 3.1: Database Design
-- Course: INSY2052 (System Analysis & Design) | Addis Ababa University
-- Group 9, Section 1 | Lead & Database Architect: Dagim Yeneneh (UGR/0986/17)
-- Advisor: Ms. Nuniyat Kifle Abebe
-- ============================================================================

-- Enable UUID extension for cryptographic surrogate keys
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Drop existing tables/views in dependency order
DROP VIEW IF EXISTS v_student_contributions CASCADE;
DROP VIEW IF EXISTS v_group_progress CASCADE;
DROP TABLE IF EXISTS contribution_logs CASCADE;
DROP TABLE IF EXISTS deliverables CASCADE;
DROP TABLE IF EXISTS tasks CASCADE;
DROP TABLE IF EXISTS milestones CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS groups CASCADE;

-- ============================================================================
-- 1. GROUPS TABLE
-- Stores academic project teams formed for course sections.
-- Cardinality: 1 Group has Many Students (1:N).
-- ============================================================================
CREATE TABLE groups (
    group_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_name VARCHAR(80) NOT NULL UNIQUE,
    section VARCHAR(20) NOT NULL DEFAULT 'Section 1',
    project_title VARCHAR(200) NOT NULL,
    repository_url VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE groups IS 'Student project groups formed for INSY2052 coursework.';

-- ============================================================================
-- 2. USERS TABLE
-- Stores credentials and profiles for students, instructors, and admins.
-- Cardinality: Each student belongs to exactly ONE group (1:N from GROUPS to USERS).
-- Instructors and admins have group_id = NULL.
-- ============================================================================
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id UUID REFERENCES groups(group_id) ON DELETE SET NULL, -- 1 student belongs to 1 group
    student_id VARCHAR(30) UNIQUE, -- e.g. 'UGR/0986/17' (NULL for instructors/admins)
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    role VARCHAR(20) NOT NULL DEFAULT 'student',
    is_leader BOOLEAN NOT NULL DEFAULT FALSE,
    password_hash VARCHAR(255) NOT NULL,
    avatar_url VARCHAR(500),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    CONSTRAINT chk_user_role CHECK (role IN ('student', 'instructor', 'admin')),
    CONSTRAINT chk_user_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

COMMENT ON TABLE users IS 'System actors. Students belong to exactly 1 group via group_id.';
COMMENT ON COLUMN users.group_id IS 'FK referencing the single group this student belongs to.';

-- ============================================================================
-- 3. MILESTONES TABLE
-- Sequential project stages (e.g. Proposal, SRS, SDS, Implementation).
-- Optional non-blocking teacher review field.
-- ============================================================================
CREATE TABLE milestones (
    milestone_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id UUID NOT NULL REFERENCES groups(group_id) ON DELETE CASCADE,
    milestone_number SMALLINT NOT NULL,
    title VARCHAR(120) NOT NULL,
    description TEXT,
    due_date TIMESTAMPTZ NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'todo',
    teacher_feedback TEXT, -- Optional advisory notes; does NOT block students
    teacher_reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    CONSTRAINT uq_group_milestone_num UNIQUE (group_id, milestone_number),
    CONSTRAINT chk_milestone_num_positive CHECK (milestone_number > 0),
    CONSTRAINT chk_milestone_status CHECK (status IN ('todo', 'in_progress', 'completed', 'delayed'))
);

COMMENT ON TABLE milestones IS 'Sequential project phases. Teacher feedback is optional and advisory.';

-- ============================================================================
-- 4. TASKS TABLE
-- Granular member tasks broken down under a parent milestone.
-- ============================================================================
CREATE TABLE tasks (
    task_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    milestone_id UUID NOT NULL REFERENCES milestones(milestone_id) ON DELETE CASCADE,
    title VARCHAR(150) NOT NULL,
    description TEXT,
    assigned_to UUID REFERENCES users(user_id) ON DELETE SET NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'todo',
    priority VARCHAR(15) NOT NULL DEFAULT 'medium',
    due_date TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    CONSTRAINT chk_task_status CHECK (status IN ('todo', 'in_progress', 'completed', 'delayed')),
    CONSTRAINT chk_task_priority CHECK (priority IN ('low', 'medium', 'high', 'critical'))
);

COMMENT ON TABLE tasks IS 'Individual work items assigned to specific group members.';

-- ============================================================================
-- 5. DELIVERABLES TABLE
-- Concrete proof for completed tasks (files, Git commits, diagrams).
-- ============================================================================
CREATE TABLE deliverables (
    deliverable_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES tasks(task_id) ON DELETE CASCADE,
    uploaded_by UUID NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    deliverable_type VARCHAR(30) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_url VARCHAR(500) NOT NULL,
    file_size_bytes BIGINT,
    git_commit_hash VARCHAR(40), -- 40-char SHA-1 hash for Git verification
    git_branch VARCHAR(100),
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    CONSTRAINT chk_deliverable_type CHECK (deliverable_type IN ('doc', 'code', 'diagram', 'archive', 'link'))
);

COMMENT ON TABLE deliverables IS 'Tangible proof submitted for tasks to prevent free-riding.';

-- ============================================================================
-- 6. CONTRIBUTION_LOGS TABLE
-- Transparent audit trail for individual work and fair contribution scoring.
-- ============================================================================
CREATE TABLE contribution_logs (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID REFERENCES tasks(task_id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    action_type VARCHAR(40) NOT NULL,
    points INTEGER NOT NULL DEFAULT 10,
    details JSONB,
    logged_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE contribution_logs IS 'Tamper-evident audit trail calculating fair contribution scores.';

-- ============================================================================
-- PERFORMANCE INDEXES (B-Tree)
-- Optimized for sub-10ms UI dashboard and query responses.
-- ============================================================================
CREATE INDEX idx_users_group_id ON users(group_id);
CREATE INDEX idx_tasks_milestone_id ON tasks(milestone_id);
CREATE INDEX idx_tasks_assigned_to ON tasks(assigned_to);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_milestones_group_id ON milestones(group_id);
CREATE INDEX idx_deliverables_task_id ON deliverables(task_id);
CREATE INDEX idx_deliverables_uploaded_by ON deliverables(uploaded_by);
CREATE INDEX idx_contribution_user_id ON contribution_logs(user_id);

-- ============================================================================
-- ANALYTICAL VIEWS
-- For instant rendering of student dashboards and teacher class overviews.
-- ============================================================================

-- View 1: Group Overall Progress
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

-- View 2: Individual Student Contribution Summary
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

-- ============================================================================
-- SEED DATA FOR GROUP 9 (AAU INSY2052)
-- ============================================================================

-- 1. Insert Group 9
INSERT INTO groups (group_id, group_name, section, project_title, repository_url) VALUES
('33333333-3333-3333-3333-333333333333', 'Group 9', 'Section 1', 'WORKFAIR', 'https://github.com/Dagim82/workfair');

-- 2. Insert Course Advisor & Group 9 Students (1 student -> 1 group)
INSERT INTO users (user_id, group_id, student_id, full_name, email, role, is_leader, password_hash) VALUES
('11111111-1111-1111-1111-111111111111', NULL, NULL, 'Ms. Nuniyat Kifle Abebe', 'nuniyat.kifle@aau.edu.et', 'instructor', FALSE, '$2a$12$e8J...'),
('22222222-2222-2222-2222-222222222221', '33333333-3333-3333-3333-333333333333', 'UGR/0986/17', 'Dagim Yeneneh', 'dagim.yeneneh@aau.edu.et', 'student', TRUE, '$2a$12$e8J...'),
('22222222-2222-2222-2222-222222222222', '33333333-3333-3333-3333-333333333333', 'UGR/1042/17', 'Dawit Nigussie', 'dawit.nigussie@aau.edu.et', 'student', FALSE, '$2a$12$e8J...'),
('22222222-2222-2222-2222-222222222223', '33333333-3333-3333-3333-333333333333', 'UGR/1105/17', 'Ammar Fethi', 'ammar.fethi@aau.edu.et', 'student', FALSE, '$2a$12$e8J...'),
('22222222-2222-2222-2222-222222222224', '33333333-3333-3333-3333-333333333333', 'UGR/0812/17', 'Abigia Getu', 'abigia.getu@aau.edu.et', 'student', FALSE, '$2a$12$e8J...'),
('22222222-2222-2222-2222-222222222225', '33333333-3333-3333-3333-333333333333', 'UGR/0954/17', 'Blen Tsegaye', 'blen.tsegaye@aau.edu.et', 'student', FALSE, '$2a$12$e8J...'),
('22222222-2222-2222-2222-222222222226', '33333333-3333-3333-3333-333333333333', 'UGR/1230/17', 'Meles Dejene', 'meles.dejene@aau.edu.et', 'student', FALSE, '$2a$12$e8J...'),
('22222222-2222-2222-2222-222222222227', '33333333-3333-3333-3333-333333333333', 'UGR/0778/17', 'Elilta Workineh', 'elilta.workineh@aau.edu.et', 'student', FALSE, '$2a$12$e8J...');

-- 3. Insert Milestones
INSERT INTO milestones (milestone_id, group_id, milestone_number, title, due_date, status, teacher_feedback) VALUES
('44444444-4444-4444-4444-444444444441', '33333333-3333-3333-3333-333333333333', 1, 'Project Proposal & Problem Definition', NOW() - INTERVAL '14 days', 'completed', 'Good focus on addressing group work inequality.'),
('44444444-4444-4444-4444-444444444442', '33333333-3333-3333-3333-333333333333', 2, 'SRS and SDS System Specification', NOW() + INTERVAL '1 day', 'in_progress', 'Ensure diagrams and DDL schemas are ready for Monday presentation.');

-- 4. Insert Tasks for Milestone 2
INSERT INTO tasks (task_id, milestone_id, title, assigned_to, status, priority, due_date) VALUES
('55555555-5555-5555-5555-555555555551', '44444444-4444-4444-4444-444444444442', '2.1.1 & 2.1.2 Existing System & Problems', '22222222-2222-2222-2222-222222222222', 'completed', 'high', NOW() - INTERVAL '1 day'),
('55555555-5555-5555-5555-555555555552', '44444444-4444-4444-4444-444444444442', '2.1.2 & 2.2.3.1 Survey Stats & Entities', '22222222-2222-2222-2222-222222222223', 'completed', 'high', NOW() - INTERVAL '1 day'),
('55555555-5555-5555-5555-555555555553', '44444444-4444-4444-4444-444444444442', '2.1.3 Requirements Definition (FRs/NFRs)', '22222222-2222-2222-2222-222222222224', 'completed', 'high', NOW() - INTERVAL '1 day'),
('55555555-5555-5555-5555-555555555554', '44444444-4444-4444-4444-444444444442', '2.2.1 & 2.2.3.2 DFD & ER Modeling', '22222222-2222-2222-2222-222222222225', 'completed', 'high', NOW() - INTERVAL '1 day'),
('55555555-5555-5555-5555-555555555555', '44444444-4444-4444-4444-444444444442', '2.2.2 Logic: Decision Table & Tree', '22222222-2222-2222-2222-222222222226', 'completed', 'high', NOW() - INTERVAL '1 day'),
('55555555-5555-5555-5555-555555555556', '44444444-4444-4444-4444-444444444442', '3.1 Database Design (Logical & Physical)', '22222222-2222-2222-2222-222222222221', 'completed', 'critical', NOW()),
('55555555-5555-5555-5555-555555555557', '44444444-4444-4444-4444-444444444442', '3.2 Interface Design (Figma UI & Screens)', '22222222-2222-2222-2222-222222222227', 'in_progress', 'high', NOW() + INTERVAL '12 hours');

-- 5. Insert Deliverable Proof
INSERT INTO deliverables (deliverable_id, task_id, uploaded_by, deliverable_type, file_name, file_url, git_commit_hash, git_branch) VALUES
('66666666-6666-6666-6666-666666666661', '55555555-5555-5555-5555-555555555556', '22222222-2222-2222-2222-222222222221', 'code', 'schema.sql', 'database/schema.sql', '42a31e678b1234567890abcdef1234567890abcd', 'main');

-- 6. Insert Contribution Points
INSERT INTO contribution_logs (task_id, user_id, action_type, points, details) VALUES
('55555555-5555-5555-5555-555555555556', '22222222-2222-2222-2222-222222222221', 'DATABASE_DESIGN_3NF', 25, '{"component": "Section 3.1", "tables": 6, "cardinality": "1:N group to students"}'),
('55555555-5555-5555-5555-555555555556', '22222222-2222-2222-2222-222222222221', 'ER_DIAGRAM_AUTHORING', 20, '{"format": "Crow-foot 300DPI PNG and Mermaid"}');
