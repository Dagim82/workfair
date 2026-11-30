import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def apply_font(run, name="Georgia", size_pt=12.0, bold=None, italic=None, color_rgb=None):
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), name)
    rFonts.set(qn('w:hAnsi'), name)
    rFonts.set(qn('w:cs'), name)
    
    if size_pt:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color_rgb:
        run.font.color.rgb = color_rgb

def create_cover_and_toc(base_doc_path, logo_path, out_docx_path):
    # Load the base document containing Section 2 and Section 3
    base_doc = Document(base_doc_path)
    
    # We will build a new document with Cover Page + Table of Contents, 
    # and then attach all existing elements from base_doc so NOTHING in the body is modified or re-colored.
    doc = Document()
    
    # Match margins from base_doc (0.75 in or 0.7 in)
    for section in doc.sections:
        section.top_margin = Inches(0.7)
        section.bottom_margin = Inches(0.7)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        
    # =========================================================================
    # 1. COVER PAGE
    # =========================================================================
    # AAU Logo
    if os.path.exists(logo_path):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(4)
        p_logo.paragraph_format.space_after = Pt(4)
        doc.add_picture(logo_path, width=Inches(1.8))
        
    # University Header
    p_u1 = doc.add_paragraph()
    p_u1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_u1.paragraph_format.space_before = Pt(2)
    p_u1.paragraph_format.space_after = Pt(1)
    r = p_u1.add_run("ADDIS ABABA UNIVERSITY")
    apply_font(r, "Georgia", 14.0, bold=True, color_rgb=RGBColor(0x1F, 0x4E, 0x79))

    p_u2 = doc.add_paragraph()
    p_u2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_u2.paragraph_format.space_before = Pt(0)
    p_u2.paragraph_format.space_after = Pt(1)
    r = p_u2.add_run("COLLEGE OF NATURAL AND COMPUTATIONAL SCIENCES")
    apply_font(r, "Georgia", 11.5, bold=True, color_rgb=RGBColor(0x2F, 0x55, 0x97))

    p_u3 = doc.add_paragraph()
    p_u3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_u3.paragraph_format.space_before = Pt(0)
    p_u3.paragraph_format.space_after = Pt(10)
    r = p_u3.add_run("School of Information Science")
    apply_font(r, "Georgia", 11.0, italic=True, color_rgb=RGBColor(0x55, 0x55, 0x55))

    # Project Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(2)
    r = p_title.add_run("WORKFAIR")
    apply_font(r, "Georgia", 22.0, bold=True, color_rgb=RGBColor(0x1F, 0x4E, 0x79))

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(8)
    r = p_sub.add_run("An Integrated University Group Project Management, Monitoring,\nand Academic Accountability System")
    apply_font(r, "Georgia", 10.5, italic=True, color_rgb=RGBColor(0x33, 0x33, 0x33))

    # Document Type
    p_doc = doc.add_paragraph()
    p_doc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_doc.paragraph_format.space_before = Pt(4)
    p_doc.paragraph_format.space_after = Pt(1)
    r = p_doc.add_run("SYSTEM ANALYSIS AND DESIGN (INSY2052)")
    apply_font(r, "Georgia", 11.5, bold=True, color_rgb=RGBColor(0x2F, 0x55, 0x97))

    p_doc2 = doc.add_paragraph()
    p_doc2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_doc2.paragraph_format.space_before = Pt(0)
    p_doc2.paragraph_format.space_after = Pt(10)
    r = p_doc2.add_run("SYSTEM REQUIREMENTS SPECIFICATION (SRS) & SYSTEM DESIGN SPECIFICATION (SDS)")
    apply_font(r, "Georgia", 10.5, bold=True, color_rgb=RGBColor(0x1F, 0x4E, 0x79))

    # Prepared By
    p_prep = doc.add_paragraph()
    p_prep.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_prep.paragraph_format.space_before = Pt(4)
    p_prep.paragraph_format.space_after = Pt(4)
    r = p_prep.add_run("PREPARED BY:")
    apply_font(r, "Georgia", 10.5, bold=True, color_rgb=RGBColor(0x1F, 0x4E, 0x79))

    # Student Table
    tbl_students = doc.add_table(rows=8, cols=3)
    tbl_students.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_students.autofit = False
    
    # Table Width & borders
    tblPr = tbl_students._tbl.tblPr
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="7200" w:type="dxa"/>'))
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

    col_w = [Inches(0.6), Inches(2.6), Inches(1.8)]
    col_dxa = [864, 3744, 2592]

    students_data = [
        ("1", "Abigia Getu", "UGR/7827/17"),
        ("2", "Ammar Fethi", "UGR/8376/17"),
        ("3", "Blen Tsegaye", "UGR/6274/17"),
        ("4", "Dagim Yeneneh", "UGR/0986/17"),
        ("5", "Dawit Nigussie", "UGR/4605/17"),
        ("6", "Elilta Workineh", "UGR/4170/17"),
        ("7", "Meles Dejene", "UGR/5052/17")
    ]

    hdr_s = tbl_students.rows[0]
    hdr_s._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for c_i, h in enumerate(["No.", "Student Name", "ID Number"]):
        c = hdr_s.cells[c_i]
        c.width = col_w[c_i]
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_dxa[c_i]}" w:type="dxa"/>'))
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1F4E79"/>'))
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        if c_i != 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        apply_font(r, "Georgia", 9.5, bold=True, color_rgb=RGBColor(0xFF, 0xFF, 0xFF))

    for r_i, s_data in enumerate(students_data):
        row = tbl_students.rows[r_i + 1]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F9FAFB" if r_i % 2 == 1 else "FFFFFF"
        for c_i, val in enumerate(s_data):
            c = row.cells[c_i]
            c.width = col_w[c_i]
            c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_dxa[c_i]}" w:type="dxa"/>'))
            if bg != "FFFFFF":
                c._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg}"/>'))
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if c_i != 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            apply_font(r, "Georgia", 9.0)

    # Metadata
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(8)
    p_meta.paragraph_format.space_after = Pt(1)
    r = p_meta.add_run("Section: 1    |    Group: 9")
    apply_font(r, "Georgia", 10.5, bold=True, color_rgb=RGBColor(0x1F, 0x4E, 0x79))

    p_adv = doc.add_paragraph()
    p_adv.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_adv.paragraph_format.space_before = Pt(0)
    p_adv.paragraph_format.space_after = Pt(2)
    r = p_adv.add_run("ADVISOR: Ms. Nuniyat Kifle Abebe")
    apply_font(r, "Georgia", 10.5, bold=True, color_rgb=RGBColor(0x33, 0x33, 0x33))

    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_date.paragraph_format.space_before = Pt(0)
    p_date.paragraph_format.space_after = Pt(1)
    r = p_date.add_run("Date of Submission: December 2026")
    apply_font(r, "Georgia", 10.0, color_rgb=RGBColor(0x55, 0x55, 0x55))

    p_loc = doc.add_paragraph()
    p_loc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_loc.paragraph_format.space_before = Pt(0)
    p_loc.paragraph_format.space_after = Pt(0)
    r = p_loc.add_run("Addis Ababa, Ethiopia")
    apply_font(r, "Georgia", 10.0, color_rgb=RGBColor(0x55, 0x55, 0x55))

    # Cover Page End - Page Break
    p_loc.add_run().add_break(WD_BREAK.PAGE)

    # =========================================================================
    # 2. TABLE OF CONTENTS
    # =========================================================================
    p_toc_title = doc.add_paragraph()
    p_toc_title.paragraph_format.space_before = Pt(10)
    p_toc_title.paragraph_format.space_after = Pt(12)
    r = p_toc_title.add_run("TABLE OF CONTENTS")
    apply_font(r, "Georgia", 16.0, bold=True, color_rgb=RGBColor(0x1F, 0x4E, 0x79))

    # TOC Entries (Clean dot leaders with right aligned page numbers)
    toc_data = [
        (1, "2. SYSTEM ANALYSIS (SRS DOCUMENTATION)", "3"),
        (2, "2.1 Determining System Requirements", "3"),
        (3, "2.1.1 Overview of the Existing System", "3"),
        (3, "2.1.2 Problems of the Existing System and Empirical Survey Evidence", "4"),
        (3, "2.1.3 Requirement Definition", "5"),
        (4, "2.1.3.1 Functional Requirements (FR-01 to FR-06)", "5"),
        (4, "2.1.3.2 Non-Functional Requirements (NFR-01 to NFR-03)", "6"),
        (2, "2.2 Structuring System Requirements", "7"),
        (3, "2.2.1 Process Modeling", "7"),
        (4, "Context Diagram", "7"),
        (4, "2.2.1.2 Logical DFDs of the New System (Level 0 and Level 1)", "8"),
        (3, "2.2.2 Logic Modeling of the New System", "10"),
        (4, "2.2.2.1 Calculation Rules (Contribution Index, Inactivity, CPM)", "10"),
        (4, "2.2.2.2 Decision Tables (Tables 1, 2, and 3)", "14"),
        (4, "2.2.2.3 Decision Trees (Trees 1, 2, and 3)", "16"),
        (3, "2.2.3 Conceptual Data Modeling of the New System", "19"),
        (4, "2.2.3.1 Identifying Entity Types and Attributes", "19"),
        (4, "2.2.3.2 ER Modeling (Crow's Foot Entity-Relationship Diagram)", "20"),
        (1, "3. SYSTEM DESIGN (SDS DOCUMENTATION)", "21"),
        (2, "3.1 Database Design", "21"),
        (3, "3.1.1 Logical Database Design (3NF Normalized Schema)", "21"),
        (3, "3.1.2 Physical Database Design (PostgreSQL 16 Data Dictionaries)", "22"),
        (2, "3.2 Interface Design", "25"),
        (3, "3.2.1 Forms and Reports Design", "25"),
        (4, "Forms Design (Task Assignment, Proof Submission, Advisor Review)", "25"),
        (4, "Reports Design (Student Kanban, Instructor Governance Grid, CI Audit)", "27"),
        (1, "REFERENCES", "29")
    ]

    for level, title, page in toc_data:
        p_toc = doc.add_paragraph()
        p_toc.paragraph_format.space_before = Pt(1)
        p_toc.paragraph_format.space_after = Pt(2)
        p_toc.paragraph_format.line_spacing = 1.15
        
        # Add tab stop with dot leader at 6.8 inches
        tab_stops = p_toc.paragraph_format.tab_stops
        tab_stops.add_tab_stop(Inches(6.8), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        
        # Indent according to level
        indent_in = 0.0 if level == 1 else (0.2 * (level - 1))
        p_toc.paragraph_format.left_indent = Inches(indent_in)
        
        is_b = (level in [1, 2])
        col = RGBColor(0x1F, 0x4E, 0x79) if level == 1 else (RGBColor(0x2F, 0x55, 0x97) if level == 2 else RGBColor(0x26, 0x26, 0x26))
        sz = 11.0 if level in [1, 2] else 10.0
        
        r_title = p_toc.add_run(title)
        apply_font(r_title, "Georgia", sz, bold=is_b, color_rgb=col)
        
        r_tab = p_toc.add_run("\t")
        apply_font(r_tab, "Georgia", sz)
        
        r_page = p_toc.add_run(page)
        apply_font(r_page, "Georgia", sz, bold=is_b, color_rgb=col)

    # TOC End - Page Break
    p_toc.add_run().add_break(WD_BREAK.PAGE)

    # =========================================================================
    # 3. ATTACH ALL EXISTING ELEMENTS FROM BASE_DOC UNTOUCHED
    # =========================================================================
    # Copy all body elements from base_doc directly into doc._body._element
    for element in base_doc._body._element:
        # Avoid copying section properties (w:sectPr) except at the very end
        if element.tag.endswith('sectPr'):
            continue
        doc._body._element.append(element)
        
    doc.save(out_docx_path)
    print(f"Document with Cover Page & TOC successfully created at: {out_docx_path}")

if __name__ == "__main__":
    base_file = "/home/dagim82/.gemini/antigravity/scratch/workfair/docs/WORKFAIR_Complete_SRS_and_SDS_Documentation.docx"
    logo_file = "/home/dagim82/.gemini/antigravity/scratch/workfair/assets/aau_logo.png"
    out_file = "/home/dagim82/.gemini/antigravity/scratch/workfair/docs/WORKFAIR_Complete_SRS_and_SDS_Documentation.docx"
    create_cover_and_toc(base_file, logo_file, out_file)
