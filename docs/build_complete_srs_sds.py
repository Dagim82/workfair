import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def append_srs_sds_sections(src_docx, out_docx):
    doc = Document(src_docx)
    
    # Locate where References begins
    ref_idx = -1
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == "References":
            ref_idx = i
            break
            
    # Save the references text so we can re-add them at the very end of the document
    ref_texts = []
    if ref_idx != -1:
        for p in doc.paragraphs[ref_idx:]:
            if p.text.strip():
                ref_texts.append(p.text.strip())
        # Remove paragraphs from ref_idx onwards
        for p in doc.paragraphs[ref_idx:]:
            p._p.getparent().remove(p._p)
            
    # Remove any trailing empty paragraphs at the end of the document
    while doc.paragraphs and not doc.paragraphs[-1].text.strip():
        p = doc.paragraphs[-1]
        p._p.getparent().remove(p._p)
        
    # Check if the last paragraph is 2.2.3 title
    if doc.paragraphs and "2.2.3" in doc.paragraphs[-1].text:
        # We will replace/re-add it with rich content
        p = doc.paragraphs[-1]
        p._p.getparent().remove(p._p)

    def set_cell_props(cell, width_in, dxa_width, bg_hex=None, top=60, bottom=60, left=80, right=80):
        cell.width = width_in
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{dxa_width}" w:type="dxa"/>'))
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)
        tcPr.append(parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>'))
        if bg_hex:
            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>'))

    def format_row(row, is_header=False):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if is_header:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(13)
        r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0x2F, 0x55, 0x97)
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        return p

    def add_body(text, space_after=3):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
        return p

    def add_bullet(text, bold_prefix=None, level=0):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
        r_b = p.add_run("• ")
        r_b.bold = True
        r_b.font.name = "Calibri"
        r_b.font.size = Pt(9.5)
        r_b.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            r_pre.font.name = "Calibri"
            r_pre.font.size = Pt(9.5)
            r_pre.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
        return p

    def add_code(code_text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.left_indent = Inches(0.2)
        r = p.add_run(code_text)
        r.font.name = "Consolas"
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
        return p

    def add_image_centered(img_path, caption, width_in=6.5):
        if os.path.exists(img_path):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            doc.add_picture(img_path, width=Inches(width_in))
            
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(2)
            p_cap.paragraph_format.space_after = Pt(6)
            rc = p_cap.add_run(caption)
            rc.font.name = "Calibri"
            rc.font.size = Pt(8.5)
            rc.font.italic = True
            rc.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    def create_table(headers, rows_data, widths, dxas):
        tbl = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        
        # Border setup
        tblPr = tbl._tbl.tblPr
        tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="10080" w:type="dxa"/>'))
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="1F4E79"/>'
            f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="1F4E79"/>'
            f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="D3D3D3"/>'
            f'  <w:insideV w:val="none"/>'
            f'  <w:left w:val="none"/>'
            f'  <w:right w:val="none"/>'
            f'</w:tblBorders>'
        )
        tblPr.append(borders)
        
        # Header
        hdr = tbl.rows[0]
        format_row(hdr, is_header=True)
        for i, h in enumerate(headers):
            c = hdr.cells[i]
            set_cell_props(c, widths[i], dxas[i], bg_hex="1F4E79", top=60, bottom=60, left=80, right=80)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            if "Null" in h or "Priority" in h or "Status" in h:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(h)
            r.bold = True
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            
        # Rows
        for r_idx, row_vals in enumerate(rows_data):
            row = tbl.rows[r_idx + 1]
            format_row(row)
            bg = "F4F6F9" if r_idx % 2 == 1 else "FFFFFF"
            for c_idx, val in enumerate(row_vals):
                c = row.cells[c_idx]
                set_cell_props(c, widths[c_idx], dxas[c_idx], bg_hex=bg, top=50, bottom=50, left=80, right=80)
                p = c.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                if c_idx == 2 and ("Yes" in val or "No" in val):
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(val)
                r.font.name = "Calibri"
                r.font.size = Pt(8.0)
                if c_idx == 0:
                    r.bold = True
                    r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
                elif "PK" in val or "FK" in val or "UNIQUE" in val:
                    r.font.color.rgb = RGBColor(0x8B, 0x00, 0x00)
                else:
                    r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
        return tbl

    # =========================================================================
    # 2.2.3 CONCEPTUAL DATA MODELING OF THE NEW SYSTEM
    # =========================================================================
    add_h1("2.2.3 Conceptual Data Modeling of the New System")
    add_body("Conceptual data modeling structures the information requirements of WORKFAIR independently of any database software or storage technology. It abstracts the core domain entities, their attributes, and the organizational relationships governing academic SDLC collaboration.")

    add_h2("2.2.3.1 Identifying Entity Types and Attributes")
    add_body("Based on the functional requirements and process flows established in Sections 2.1 and 2.2, seven key entity types are identified:")

    add_bullet("Represents all human actors authenticated to access the system (Students, Instructors, and Administrators). Attributes include user_id (primary surrogate identifier), student_id (AAU institutional identifier, unique for students), full_name, email (unique institutional contact), role ('student', 'instructor', 'admin'), is_leader (boolean flag indicating team leadership), password_hash (bcrypt salted authentication hash), avatar_url, and created_at.", bold_prefix="1. USER: ")
    add_bullet("Represents an academic project team established within a course section. Attributes include group_id (primary identifier), group_name (unique team label, e.g. 'Group 9'), section (class section identifier), project_title (approved project title), repository_url (GitHub repository link), created_at, and updated_at.", bold_prefix="2. GROUP: ")
    add_bullet("Represents a scheduled, stage-gated SDLC phase (Proposal, SRS, SDS, Implementation, Final Defense). Attributes include milestone_id (primary identifier), milestone_number (sequential integer order), title, description, due_date (scheduled completion deadline), status ('todo', 'in_progress', 'completed', 'delayed'), teacher_feedback (optional advisory guidance text), teacher_reviewed_at, and created_at.", bold_prefix="3. MILESTONE: ")
    add_bullet("Represents an individual work package assigned to a team member within a milestone. Attributes include task_id (primary identifier), title, description, status ('todo', 'in_progress', 'completed', 'delayed'), priority ('low', 'medium', 'high', 'critical'), due_date, completed_at, duration_days (working days estimate), and derived CPM scheduling attributes: Earliest Start (ES), Earliest Finish (EF), Latest Start (LS), Latest Finish (LF), Float, and is_critical.", bold_prefix="4. TASK: ")
    add_bullet("Represents tangible proof of work submitted to verify completion of a task and prevent free-riding. Attributes include deliverable_id (primary identifier), deliverable_type ('doc', 'code', 'diagram', 'archive', 'link'), file_name, file_url (storage path), file_size_bytes, git_commit_hash (40-character SHA-1 verification hash), git_branch, and uploaded_at.", bold_prefix="5. DELIVERABLE: ")
    add_bullet("Represents an immutable, timestamped event log used to objectively calculate the Contribution Index and track individual participation. Attributes include log_id (primary identifier), action_type (e.g. TASK_COMPLETED, DELIVERABLE_VERIFIED), points (contribution weight), details (structured audit payload), and logged_at.", bold_prefix="6. CONTRIBUTION_LOG: ")
    add_bullet("Represents structured peer assessment records completed by teammates at milestone boundaries to evaluate collaboration and reliability. Attributes include assessment_id (primary identifier), rating (1 to 5 numeric scale), comments, and submitted_at.", bold_prefix="7. PEER_ASSESSMENT: ")

    add_h2("2.2.3.2 ER Modeling")
    add_body("The Entity-Relationship (ER) model formalizes the structural relationships, cardinalities, and participation constraints across the domain entities:")
    add_bullet("One Group contains many Students (1:N). In reverse, each Student belongs to exactly one Group (1:1). In the relational schema, this strict constraint is enforced by placing `group_id` directly in the `users` relation, eliminating unnecessary intermediary tables. Instructors maintain `group_id = NULL`.", bold_prefix="GROUPS to USERS (1:N): ")
    add_bullet("One Group has sequential Milestones (1:N). If a group record is removed, its milestones cascade delete.", bold_prefix="GROUPS to MILESTONES (1:N): ")
    add_bullet("One Milestone contains multiple member Tasks (1:N). Each Task belongs to exactly one Milestone.", bold_prefix="MILESTONES to TASKS (1:N): ")
    add_bullet("One Student is assigned multiple Tasks (1:N). If a student account is removed, existing tasks retain history via `ON DELETE SET NULL`.", bold_prefix="USERS to TASKS (1:N): ")
    add_bullet("One Task produces multiple tangible Deliverables (1:N). Each Deliverable provides concrete proof for exactly one Task.", bold_prefix="TASKS to DELIVERABLES (1:N): ")
    add_bullet("One Student uploads multiple Deliverables (1:N). Deliverables maintain strict submitter audit accountability.", bold_prefix="USERS to DELIVERABLES (1:N): ")
    add_bullet("Tasks and Users log immutable events into Contribution Logs (1:N) to drive the automated Contribution Index (CI).", bold_prefix="Events to CONTRIBUTION_LOGS (1:N): ")

    # Add ER Diagram image
    er_img = "/home/dagim82/.gemini/antigravity/scratch/workfair/database/er_diagram.png"
    add_image_centered(er_img, "Figure 2.1: WORKFAIR Entity-Relationship (ER) Diagram (Crow's Foot Notation | 1 Group : Many Students)")

    # =========================================================================
    # 3 SYSTEM DESIGN (SDS)
    # =========================================================================
    add_h1("3 System Design (System Design Specification - SDS)")
    add_body("This section specifies the System Design Specification (SDS) for WORKFAIR. It details the logical and physical database architectures (Section 3.1) and the comprehensive user interface forms and analytical reports (Section 3.2).")

    # 3.1 DATABASE DESIGN
    add_h2("3.1 Database Design")
    add_body("Database design translates the conceptual ER model into a high-performance, normalized relational schema optimized for PostgreSQL 16.")

    add_h3("3.1.1 Logical Database Design")
    add_body("The logical database schema is normalized up to Third Normal Form (3NF) to eliminate insertion, update, and deletion anomalies:")
    add_code(
        "GROUPS (group_id [PK], group_name [UNIQUE], section, project_title, repository_url, created_at, updated_at)\n"
        "USERS (user_id [PK], group_id* [FK -> GROUPS], student_id [UNIQUE], full_name, email [UNIQUE], role, is_leader, password_hash, created_at)\n"
        "MILESTONES (milestone_id [PK], group_id* [FK -> GROUPS], milestone_number, title, due_date, status, teacher_feedback, created_at)\n"
        "TASKS (task_id [PK], milestone_id* [FK -> MILESTONES], title, description, assigned_to* [FK -> USERS], status, priority, due_date, completed_at)\n"
        "DELIVERABLES (deliverable_id [PK], task_id* [FK -> TASKS], uploaded_by* [FK -> USERS], deliverable_type, file_name, file_url, git_commit_hash, uploaded_at)\n"
        "CONTRIBUTION_LOGS (log_id [PK], task_id* [FK -> TASKS], user_id* [FK -> USERS], action_type, points, details, logged_at)"
    )

    add_bullet("All attributes are atomic and indivisible. Multi-valued repeating groups (such as deliverable attachments or milestone tasks) are normalized into independent child relations.", bold_prefix="1NF: ")
    add_bullet("The schema satisfies 1NF and contains no partial functional dependencies. Every non-key attribute is dependent on the whole primary key.", bold_prefix="2NF: ")
    add_bullet("The schema satisfies 2NF and contains no transitive dependencies (no non-key attribute determines another non-key attribute). For instance, group metadata is not duplicated in tasks, eliminating update anomalies.", bold_prefix="3NF: ")

    add_h3("3.1.2 Physical Database Design")
    add_body("Physical database design defines the concrete PostgreSQL 16 storage structures, data types, constraints, and secondary index specifications.")

    dict_widths = [Inches(1.4), Inches(1.3), Inches(0.7), Inches(1.5), Inches(2.1)]
    dict_dxas = [2016, 1872, 1008, 2160, 3024]
    dict_headers = ["Column Name", "Physical Type", "Null?", "Constraint / Default", "Description"]

    # Table 1: GROUPS
    add_h3("Table 13: Physical Data Dictionary — GROUPS")
    grp_rows = [
        ("group_id", "UUID", "No", "PK, gen_random_uuid()", "Unique team identifier"),
        ("group_name", "VARCHAR(80)", "No", "UNIQUE", "Official team name (e.g. Group 9)"),
        ("section", "VARCHAR(20)", "No", "DEFAULT 'Section 1'", "Class section code"),
        ("project_title", "VARCHAR(200)", "No", "None", "Project title (e.g. WORKFAIR)"),
        ("repository_url", "VARCHAR(255)", "Yes", "None", "Connected GitHub repository URL"),
        ("created_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Timestamp of group setup"),
        ("updated_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Timestamp of last modification")
    ]
    create_table(dict_headers, grp_rows, dict_widths, dict_dxas)

    # Table 2: USERS
    add_h3("Table 14: Physical Data Dictionary — USERS (1 Student : 1 Group)")
    user_rows = [
        ("user_id", "UUID", "No", "PK, gen_random_uuid()", "Unique primary user identifier"),
        ("group_id", "UUID", "Yes", "FK -> groups.group_id SET NULL", "Enforces 1 student belongs to 1 group"),
        ("student_id", "VARCHAR(30)", "Yes", "UNIQUE", "AAU student ID (e.g. UGR/0986/17)"),
        ("full_name", "VARCHAR(120)", "No", "None", "Full legal name of user"),
        ("email", "VARCHAR(255)", "No", "UNIQUE, Regex checked", "Institutional email address"),
        ("role", "VARCHAR(20)", "No", "CHECK in ('student','instructor')", "System authorization role"),
        ("is_leader", "BOOLEAN", "No", "DEFAULT FALSE", "True if student is group leader"),
        ("password_hash", "VARCHAR(255)", "No", "None", "Bcrypt hashed password"),
        ("created_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Account creation timestamp")
    ]
    create_table(dict_headers, user_rows, dict_widths, dict_dxas)

    # Table 3: MILESTONES
    add_h3("Table 15: Physical Data Dictionary — MILESTONES")
    m_rows = [
        ("milestone_id", "UUID", "No", "PK, gen_random_uuid()", "Unique milestone identifier"),
        ("group_id", "UUID", "No", "FK -> groups.group_id CASCADE", "Associated student group"),
        ("milestone_number", "SMALLINT", "No", "CHECK (milestone_number > 0)", "Phase sequence index (1, 2, 3...)"),
        ("title", "VARCHAR(120)", "No", "None", "Stage title (e.g. 'SRS & SDS')"),
        ("due_date", "TIMESTAMPTZ", "No", "None", "Milestone submission deadline"),
        ("status", "VARCHAR(20)", "No", "CHECK in ('todo','in_progress','completed')", "Current lifecycle status"),
        ("teacher_feedback", "TEXT", "Yes", "None", "Optional non-blocking instructor advice"),
        ("created_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Timestamp milestone was created")
    ]
    create_table(dict_headers, m_rows, dict_widths, dict_dxas)

    # Table 4: TASKS
    add_h3("Table 16: Physical Data Dictionary — TASKS")
    t_rows = [
        ("task_id", "UUID", "No", "PK, gen_random_uuid()", "Unique task identifier"),
        ("milestone_id", "UUID", "No", "FK -> milestones.milestone_id CASCADE", "Parent milestone stage"),
        ("title", "VARCHAR(150)", "No", "None", "Task title"),
        ("description", "TEXT", "Yes", "None", "Work instructions"),
        ("assigned_to", "UUID", "Yes", "FK -> users.user_id SET NULL", "Assigned team member"),
        ("status", "VARCHAR(20)", "No", "CHECK in ('todo','in_progress','completed')", "Task execution status"),
        ("priority", "VARCHAR(15)", "No", "DEFAULT 'medium'", "Priority level (low, medium, high)"),
        ("due_date", "TIMESTAMPTZ", "No", "None", "Individual task deadline"),
        ("completed_at", "TIMESTAMPTZ", "Yes", "None", "Actual completion timestamp")
    ]
    create_table(dict_headers, t_rows, dict_widths, dict_dxas)

    # Table 5: DELIVERABLES
    add_h3("Table 17: Physical Data Dictionary — DELIVERABLES")
    d_rows = [
        ("deliverable_id", "UUID", "No", "PK, gen_random_uuid()", "Unique deliverable ID"),
        ("task_id", "UUID", "No", "FK -> tasks.task_id CASCADE", "Associated task item"),
        ("uploaded_by", "UUID", "No", "FK -> users.user_id RESTRICT", "Submitting student"),
        ("deliverable_type", "VARCHAR(30)", "No", "CHECK in ('doc','code','diagram','link')", "Artifact category"),
        ("file_name", "VARCHAR(255)", "No", "None", "Uploaded file name"),
        ("file_url", "VARCHAR(500)", "No", "None", "Storage path or URL"),
        ("git_commit_hash", "VARCHAR(40)", "Yes", "None", "40-char SHA-1 Git commit proof"),
        ("uploaded_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Exact upload timestamp")
    ]
    create_table(dict_headers, d_rows, dict_widths, dict_dxas)

    # Table 6: CONTRIBUTION_LOGS
    add_h3("Table 18: Physical Data Dictionary — CONTRIBUTION_LOGS")
    c_rows = [
        ("log_id", "UUID", "No", "PK, gen_random_uuid()", "Unique audit log ID"),
        ("task_id", "UUID", "Yes", "FK -> tasks.task_id CASCADE", "Associated task"),
        ("user_id", "UUID", "No", "FK -> users.user_id CASCADE", "Target student member"),
        ("action_type", "VARCHAR(40)", "No", "None", "Event action tag"),
        ("points", "INTEGER", "No", "DEFAULT 10", "Contribution weight points"),
        ("details", "JSONB", "Yes", "None", "Structured metadata"),
        ("logged_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Timestamp event was recorded")
    ]
    create_table(dict_headers, c_rows, dict_widths, dict_dxas)

    add_body("B-Tree secondary indexes are created on high-frequency foreign keys (`users.group_id`, `tasks.milestone_id`, `tasks.assigned_to`, `deliverables.task_id`) to maintain sub-10ms query execution across dashboard and Kanban views.")

    # =========================================================================
    # 3.2 INTERFACE DESIGN
    # =========================================================================
    add_h2("3.2 Interface Design")
    add_body("Interface design establishes the visual layouts, input data entry forms, and analytical decision reports for students and instructors, adhering to Jakob Nielsen's usability heuristics.")

    add_h3("3.2.1 Forms and Reports Design")
    add_body("The user interface is decomposed into four operational data-entry forms and four analytical visualization reports.")

    # Forms
    add_h3("Forms Design (Data Entry & Input Validation)")
    add_bullet("Enables group leaders or members to decompose a milestone into individual work packages. Inputs include milestone selector, task title, detailed description, assigned student dropdown, priority, estimated duration (working days), prerequisite predecessor task selector (for CPM scheduling), and due date. Validation enforces that task deadlines cannot exceed the parent milestone deadline.", bold_prefix="Form 1: Milestone Task Assignment Form: ")
    add_bullet("Enables students to submit concrete proof of work. Inputs include task selector, artifact type selector (Document, Code Script, Diagram, Archive, External URL), file drag-and-drop zone (50MB maximum, supporting .pdf, .docx, .sql, .png, .zip), Git commit SHA-1 hash (with live GitHub API verification), working branch name, and summary notes.", bold_prefix="Form 2: Proof-of-Work Deliverable Submission Form: ")
    add_bullet("Enables peer assessment at milestone boundaries. Inputs include teammate selector, structured 4-factor Likert scale (1 to 5) evaluating Quality, Timeliness, Communication, and Initiative, paired with a mandatory constructive comments field.", bold_prefix="Form 3: Structured Peer Assessment Form: ")
    add_bullet("Enables course instructors to review milestone submissions. Inputs include milestone selector, review decision ('Approved', 'Needs Revision', 'Advisory Feedback'), qualitative feedback comments, and suggested improvement guidance.", bold_prefix="Form 4: Advisor Milestone Feedback Form: ")

    forms_img = "/home/dagim82/.gemini/antigravity/scratch/workfair/docs/ui_wireframes/forms_wireframes.png"
    add_image_centered(forms_img, "Figure 3.2: User Interface Forms Design (Task Assignment and Deliverable Submission Forms)")

    # Reports
    add_h3("Reports Design (Analytical Dashboards & Output Visualizations)")
    add_bullet("Interactive student operational view displaying overall group progress percentage, milestone timeline progress bar, 3-column Kanban board (To Do, In Progress, Done/Verified) with assignee avatars, priority tags, and deliverable badges, alongside an individual Contribution Index meter (CI score 0 to 100) and dependency slippage alerts.", bold_prefix="Report 1: Student Project Kanban & Milestone Progress Dashboard: ")
    add_bullet("High-density administrative view enabling instructors to monitor all course project groups simultaneously. Displays group name, project title, current SDLC stage, forecast schedule slippage (+X days), flagged inactive members count, and color-coded Decision Table Health Status (Green, Yellow, Red) with one-click access to review submissions.", bold_prefix="Report 2: Instructor Multi-Group Governance & Early-Warning Grid: ")
    add_bullet("Transparent student accountability audit report detailing individual performance across the four weighted factors: Tasks Done (35%), Accepted Files (30%), Peer Rating (20%), and On-Time Delivery (15%), alongside historical daily gap metrics against the group average (25% threshold).", bold_prefix="Report 3: Individual Contribution Index (CI) Breakdown Report: ")
    add_bullet("Visual timeline illustrating project forward and backward passes, earliest/latest times, critical-path tasks with zero float highlighted in red, non-critical tasks with available float in blue, and real-time delay propagation alerts.", bold_prefix="Report 4: Critical Path & Schedule Slippage Forecast Report: ")

    reports_img = "/home/dagim82/.gemini/antigravity/scratch/workfair/docs/ui_wireframes/reports_wireframes.png"
    add_image_centered(reports_img, "Figure 3.3: User Interface Reports Design (Student Kanban Dashboard and Instructor Multi-Group Grid)")

    # =========================================================================
    # REFERENCES SECTION
    # =========================================================================
    add_h1("References")
    if ref_texts:
        for t in ref_texts[1:]:  # skip the word 'References' itself
            add_bullet(t, level=0)
    else:
        add_bullet("Aggarwal, P., & O'Brien, C. L. (2008). Social loafing on group projects: Structural antecedents and effect on student satisfaction. Journal of Marketing Education, 30(3), 255–264. https://doi.org/10.1177/0273475308322283")
        add_bullet("van den Herik, E.-M., & Benning, T. M. (2021). A students' preferences-based approach to select methods for detecting and handling free-riding. Journal of Marketing Education, 43(2), 233–243. https://doi.org/10.1177/0273475321992109")
        add_bullet("Brooks, F. P., Jr. (1995). The Mythical Man-Month: Essays on Software Engineering (Anniversary ed.). Addison-Wesley.")
        add_bullet("Ethiopian Higher Education ICT Infrastructure Survey Report. (2024). Survey of 1,323 University Students across Addis Ababa University and Regional Institutions on Connectivity and Device Ownership. School of Information Science, Addis Ababa University.")

    doc.save(out_docx)
    print(f"Full combined document successfully saved to: {out_docx}")

if __name__ == "__main__":
    src = "/home/dagim82/.gemini/antigravity/brain/d2b1ea3b-8222-4231-bd81-d2c8b093e99e/.user_uploaded/media_1796040657294_2de9ec89.docx"
    dst = "/home/dagim82/.gemini/antigravity/scratch/workfair/docs/WORKFAIR_Complete_SRS_and_SDS_Documentation.docx"
    append_srs_sds_sections(src, dst)
