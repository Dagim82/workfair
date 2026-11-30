import os
import subprocess
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def build_database_design_doc(output_docx):
    doc = Document()
    
    # Page setup - 0.7 in margins
    for section in doc.sections:
        section.top_margin = Inches(0.7)
        section.bottom_margin = Inches(0.7)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        
        # Header
        hdr = section.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("WORKFAIR — SDS Section 3.1: Database Design (Dagim Yeneneh)")
        hrun.font.name = "Calibri"
        hrun.font.size = Pt(8.5)
        hrun.font.italic = True
        hrun.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)
        
        # Footer
        ftr = section.footer
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fp.paragraph_format.tab_stops.add_tab_stop(Inches(7.0), WD_TAB_ALIGNMENT.RIGHT)
        
        frun1 = fp.add_run("INSY2052 | Group 9, Section 1 | Advisor: Ms. Nuniyat Kifle")
        frun1.font.name = "Calibri"
        frun1.font.size = Pt(8.5)
        frun1.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)
        
        frun2 = fp.add_run("\tPage ")
        frun2.font.name = "Calibri"
        frun2.font.size = Pt(8.5)
        frun2.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)
        
        fld_pg = parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"><w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="17"/><w:color w:val="7F8C8D"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>')
        fp._p.append(fld_pg)
        
        frun3 = fp.add_run(" of ")
        frun3.font.name = "Calibri"
        frun3.font.size = Pt(8.5)
        frun3.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)
        
        fld_npg = parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="NUMPAGES"><w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="17"/><w:color w:val="7F8C8D"/></w:rPr><w:t>6</w:t></w:r></w:fldSimple>')
        fp._p.append(fld_npg)

    def set_cell_properties(cell, width_in, dxa_width, bg_hex=None, top=70, bottom=70, left=90, right=90):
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
        
        # Vertical center
        tcPr.append(parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>'))
        
        if bg_hex:
            shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>')
            tcPr.append(shd)

    def set_table_borders(table, color="D3D3D3"):
        tblPr = table._tbl.tblPr
        tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="10080" w:type="dxa"/>'))
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="1F4E79"/>'
            f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="1F4E79"/>'
            f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'  <w:insideV w:val="none"/>'
            f'  <w:left w:val="none"/>'
            f'  <w:right w:val="none"/>'
            f'</w:tblBorders>'
        )
        tblPr.append(borders)

    def format_row(row, is_header=False):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if is_header:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

    def add_title(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(16)
        run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        return p

    def add_subtitle(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        return p

    def add_h1(text):
        p = doc.add_paragraph(style='Heading 1')
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        return p

    def add_h2(text):
        p = doc.add_paragraph(style='Heading 2')
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0x2F, 0x55, 0x97)
        return p

    def add_body(text, space_after=3):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9.0)
        r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
        return p

    def add_bullet(text, bold_prefix=None, level=0):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            r_pre.font.name = "Calibri"
            r_pre.font.size = Pt(9.0)
            r_pre.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9.0)
        r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
        return p

    def add_code_block(code_text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.left_indent = Inches(0.2)
        r = p.add_run(code_text)
        r.font.name = "Consolas"
        r.font.size = Pt(8.0)
        r.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
        return p

    # ---------------- DOCUMENT CONTENT ----------------
    add_title("WORKFAIR — System Design Specification (SDS)")
    add_subtitle("Section 3.1: Database Design | Student: Dagim Yeneneh (UGR/0986/17) | Section 1, Group 9 | Advisor: Ms. Nuniyat Kifle")

    add_body("This document specifies Section 3.1 (Database Design) of the System Design Specification for WORKFAIR. It details the complete Entity-Relationship (ER) model with fixed 1:N student-to-group cardinality, the normalized 3NF relational schema (Section 3.1.1), and the complete physical data dictionary and PostgreSQL 16 DDL implementation (Section 3.1.2).")

    # =========================================================================
    # ER DIAGRAM SECTION
    # =========================================================================
    add_h1("1. Entity-Relationship (ER) Diagram & Cardinality")
    add_body("The Entity-Relationship model establishes a strict One-to-Many (1:N) relationship between GROUPS and USERS: one student group has many students, and each student belongs to exactly one group.")
    
    er_img_path = "/home/dagim82/.gemini/antigravity/scratch/workfair/database/er_diagram.png"
    if os.path.exists(er_img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(3)
        doc.add_picture(er_img_path, width=Inches(6.8))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(8)
        rc = p_cap.add_run("Figure 3.1: WORKFAIR Entity-Relationship Diagram (Crow's Foot Notation | 1 Group : Many Students)")
        rc.font.name = "Calibri"
        rc.font.size = Pt(8.0)
        rc.font.italic = True
        rc.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    add_bullet("One Group contains many Students (1:N). In reverse, each Student belongs to exactly one Group (1:1). In the database, the foreign key `group_id` is stored directly on `users`, and an `is_leader` boolean flag marks the student group leader.", bold_prefix="Groups to Students (1:N): ")
    add_bullet("One Group has sequential Milestones (1:N). Milestones cascade delete when a group is deleted.", bold_prefix="Groups to Milestones (1:N): ")
    add_bullet("One Milestone contains granular member Tasks (1:N).", bold_prefix="Milestones to Tasks (1:N): ")
    add_bullet("One Student is assigned multiple Tasks (1:N). If a student account is removed, tasks retain their history (`ON DELETE SET NULL`).", bold_prefix="Students to Tasks (1:N): ")
    add_bullet("One Task can have multiple tangible Deliverable proofs (1:N), such as documents or Git commits.", bold_prefix="Tasks to Deliverables (1:N): ")

    # =========================================================================
    # 3.1.1 LOGICAL DATABASE DESIGN
    # =========================================================================
    add_h1("3.1.1 Logical Database Design")
    add_body("Logical database design maps the conceptual entities into a relational model in Third Normal Form (3NF), enforcing referential, domain, and entity integrity.")

    add_h2("3.1.1.1 Relational Schema in Third Normal Form (3NF)")
    add_code_block(
        "GROUPS (group_id [PK], group_name [UNIQUE], section, project_title, repository_url, created_at, updated_at)\n"
        "USERS (user_id [PK], group_id* [FK -> GROUPS], student_id [UNIQUE], full_name, email [UNIQUE], role, is_leader, password_hash, created_at)\n"
        "MILESTONES (milestone_id [PK], group_id* [FK -> GROUPS], milestone_number, title, due_date, status, teacher_feedback, created_at)\n"
        "TASKS (task_id [PK], milestone_id* [FK -> MILESTONES], title, description, assigned_to* [FK -> USERS], status, priority, due_date, completed_at)\n"
        "DELIVERABLES (deliverable_id [PK], task_id* [FK -> TASKS], uploaded_by* [FK -> USERS], deliverable_type, file_name, file_url, git_commit_hash, uploaded_at)\n"
        "CONTRIBUTION_LOGS (log_id [PK], task_id* [FK -> TASKS], user_id* [FK -> USERS], action_type, points, details, logged_at)"
    )

    add_h2("3.1.1.2 Normalization Proof & Analysis")
    add_bullet("All attributes are atomic and indivisible. Multi-valued repeating groups (such as deliverable attachments or milestone tasks) are normalized into independent child relations.", bold_prefix="1NF: ")
    add_bullet("The schema satisfies 1NF and contains no partial functional dependencies. Every non-key attribute is dependent on the whole primary key.", bold_prefix="2NF: ")
    add_bullet("The schema satisfies 2NF and contains no transitive dependencies (no non-key attribute determines another non-key attribute). For instance, group metadata is not duplicated in tasks, eliminating update anomalies.", bold_prefix="3NF: ")

    # =========================================================================
    # 3.1.2 PHYSICAL DATABASE DESIGN
    # =========================================================================
    add_h1("3.1.2 Physical Database Design")
    add_body("Physical database design defines the PostgreSQL 16 implementation, including concrete data types, nullability, primary/foreign keys, indexes, and table schemas.")

    col_widths = [Inches(1.4), Inches(1.3), Inches(0.7), Inches(1.5), Inches(2.1)]
    col_dxas = [2016, 1872, 1008, 2160, 3024]

    def create_dictionary_table(headers, rows_data):
        tbl = doc.add_table(rows=len(rows_data) + 1, cols=5)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        set_table_borders(tbl)
        
        # Header Row
        hdr = tbl.rows[0]
        format_row(hdr, is_header=True)
        for i, h in enumerate(headers):
            c = hdr.cells[i]
            set_cell_properties(c, col_widths[i], col_dxas[i], bg_hex="1F4E79", top=60, bottom=60, left=80, right=80)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            if i == 2:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(h)
            r.bold = True
            r.font.name = "Calibri"
            r.font.size = Pt(8.0)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            
        # Data Rows
        for r_idx, row_vals in enumerate(rows_data):
            row = tbl.rows[r_idx + 1]
            format_row(row)
            bg = "F4F6F9" if r_idx % 2 == 1 else "FFFFFF"
            for c_idx, val in enumerate(row_vals):
                c = row.cells[c_idx]
                set_cell_properties(c, col_widths[c_idx], col_dxas[c_idx], bg_hex=bg, top=50, bottom=50, left=80, right=80)
                p = c.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                if c_idx == 2:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(val)
                r.font.name = "Calibri"
                r.font.size = Pt(7.5)
                if c_idx == 0:
                    r.bold = True
                    r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
                elif "PK" in val or "FK" in val or "UNIQUE" in val:
                    r.font.color.rgb = RGBColor(0x8B, 0x00, 0x00)
                else:
                    r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
        return tbl

    headers = ["Column Name", "Physical Type", "Null?", "Constraint / Default", "Description"]

    # Table 1: GROUPS
    add_h2("Table 1: GROUPS (Academic Project Teams)")
    grp_rows = [
        ("group_id", "UUID", "No", "PK, gen_random_uuid()", "Unique team identifier"),
        ("group_name", "VARCHAR(80)", "No", "UNIQUE", "Official team name (e.g. Group 9)"),
        ("section", "VARCHAR(20)", "No", "DEFAULT 'Section 1'", "Class section code"),
        ("project_title", "VARCHAR(200)", "No", "None", "Project title (e.g. WORKFAIR)"),
        ("repository_url", "VARCHAR(255)", "Yes", "None", "Connected GitHub repository URL"),
        ("created_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Timestamp of group setup"),
        ("updated_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Timestamp of last modification")
    ]
    create_dictionary_table(headers, grp_rows)

    # Table 2: USERS
    add_h2("Table 2: USERS (Students, Instructors, Admins | 1 Student : 1 Group)")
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
    create_dictionary_table(headers, user_rows)

    # Table 3: MILESTONES
    add_h2("Table 3: MILESTONES (Project Stages & Advisory Review)")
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
    create_dictionary_table(headers, m_rows)

    # Table 4: TASKS
    add_h2("Table 4: TASKS (Granular Member Work Breakdown)")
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
    create_dictionary_table(headers, t_rows)

    # Table 5: DELIVERABLES
    add_h2("Table 5: DELIVERABLES (Submitted Files & Git Verification)")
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
    create_dictionary_table(headers, d_rows)

    # Table 6: CONTRIBUTION_LOGS
    add_h2("Table 6: CONTRIBUTION_LOGS (Audit Trail & Fair Scoring)")
    c_rows = [
        ("log_id", "UUID", "No", "PK, gen_random_uuid()", "Unique audit log ID"),
        ("task_id", "UUID", "Yes", "FK -> tasks.task_id CASCADE", "Associated task"),
        ("user_id", "UUID", "No", "FK -> users.user_id CASCADE", "Target student member"),
        ("action_type", "VARCHAR(40)", "No", "None", "Event action tag"),
        ("points", "INTEGER", "No", "DEFAULT 10", "Contribution weight points"),
        ("details", "JSONB", "Yes", "None", "Structured metadata"),
        ("logged_at", "TIMESTAMPTZ", "No", "DEFAULT NOW()", "Timestamp event was recorded")
    ]
    create_dictionary_table(headers, c_rows)

    # 3.1.2.3 Indexing Strategy
    add_h2("3.1.2.3 Performance Indexing Strategy")
    add_body("To ensure instant dashboard response times, the following B-Tree secondary indexes are created:")
    add_bullet("`idx_users_group_id`: Speeds up team roster lookups.", bold_prefix="Student Group Index: ")
    add_bullet("`idx_tasks_milestone_id`: Optimizes milestone Kanban board rendering.", bold_prefix="Tasks by Milestone: ")
    add_bullet("`idx_tasks_assigned_to`: Accelerates personal student dashboard queries.", bold_prefix="Tasks by Assigned Student: ")
    add_bullet("`idx_deliverables_task_id`: Optimizes deliverable verification lookups.", bold_prefix="Deliverables by Task: ")

    doc.save(output_docx)
    print(f"Clean formatted document saved to: {output_docx}")

if __name__ == "__main__":
    out_docx = "/home/dagim82/.gemini/antigravity/scratch/workfair/docs/WORKFAIR_Database_Design_Section_3.1.docx"
    build_database_design_doc(out_docx)
