import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def apply_font_georgia(run, size_pt=12.0, bold=None, color_rgb=None):
    run.font.name = "Georgia"
    # Ensure w:rFonts has ascii, hAnsi, cs set to Georgia
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), 'Georgia')
    rFonts.set(qn('w:hAnsi'), 'Georgia')
    rFonts.set(qn('w:cs'), 'Georgia')
    
    if size_pt:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if color_rgb:
        run.font.color.rgb = color_rgb

def fix_document(input_path, output_path):
    doc = Document(input_path)
    
    # -------------------------------------------------------------
    # 1. UPDATE CI FORMULA & EXPLANATION (Paragraphs around 56-80)
    # -------------------------------------------------------------
    for i, p in enumerate(doc.paragraphs):
        txt = p.text.strip()
        
        # Paragraph 59: CI definition
        if "The Contribution Index (CI) is a weighted score ranging from 0 to 100" in txt:
            p.text = "The Contribution Index (CI) is an objective, weighted score ranging from 0 to 100 that measures an individual student's contribution to group work. It combines three verifiable factors: task completion, approved deliverables, and on-time submission."
            for r in p.runs:
                apply_font_georgia(r, 12.0)
                
        # Paragraph 62: Formula
        elif "CI = 100 x (0.35T + 0.30A" in txt:
            p.text = "                CI = 100 x (0.45T + 0.35A + 0.20O)"
            for r in p.runs:
                apply_font_georgia(r, 12.0, bold=True)
                
        # Paragraphs 63-67: Formula breakdown
        elif "P= Peer Rating" in txt:
            p.text = "" # remove peer rating run
        elif "T= Tasks Done" in txt:
            p.text = "T = Tasks Done (45% weight)"
            for r in p.runs:
                apply_font_georgia(r, 12.0)
        elif "A = Accepted Files" in txt:
            p.text = "A = Accepted Files (35% weight)"
            for r in p.runs:
                apply_font_georgia(r, 12.0)
        elif "O= On-Time Delivery" in txt:
            p.text = "O = On-Time Delivery (20% weight)"
            for r in p.runs:
                apply_font_georgia(r, 12.0)
                
        # Table 1 heading
        elif "Table 1. The four factors of the Contribution Index" in txt:
            p.text = "Table 1. The three factors of the Contribution Index"
            for r in p.runs:
                apply_font_georgia(r, 12.0, bold=True)
                
        # Member A worked example
        elif "CI = 100 x (0.35" in txt and "0.85" in txt:
            p.text = "CI = 100 x (0.45 × 0.90 + 0.35 × 0.85 + 0.20 × 0.90)"
            for r in p.runs:
                apply_font_georgia(r, 12.0)
        elif "= 100 x 0.865" in txt:
            p.text = "= 100 x (0.405 + 0.2975 + 0.180) = 100 x 0.8825"
            for r in p.runs:
                apply_font_georgia(r, 12.0)
        elif "=86.5" in txt:
            p.text = "= 88.3"
            for r in p.runs:
                apply_font_georgia(r, 12.0, bold=True)
                
        # Note paragraph about proposal
        elif "Note: The approved project proposal defines the Contribution Index" in txt:
            p.text = "Note: In alignment with the approved project proposal and objective academic evaluation, the Contribution Index relies exclusively on tangible, verifiable deliverables and timestamped milestones, eliminating subjective peer scoring."
            for r in p.runs:
                apply_font_georgia(r, 11.0, color_rgb=RGBColor(0x55, 0x55, 0x55))
                
        # Section 2.2.3.1: remove 7. PEER_ASSESSMENT
        elif "7. PEER_ASSESSMENT" in txt:
            p.text = "" # remove peer assessment entity
            
        # Section 3.2.1: remove Form 3: Peer assessment
        elif "Form 3: Structured Peer Assessment Form" in txt:
            p.text = "" # remove form 3
        elif "Form 4: Advisor Milestone Feedback Form" in txt:
            p.text = "• Form 3: Advisor Milestone Feedback Form: Enables course instructors to review milestone submissions. Inputs include milestone selector, review decision ('Approved', 'Needs Revision', 'Advisory Feedback'), qualitative feedback comments, and suggested improvement guidance."
            for r in p.runs:
                apply_font_georgia(r, 12.0)
        elif "Report 3: Individual Contribution Index (CI) Breakdown Report" in txt:
            p.text = "• Report 3: Individual Contribution Index (CI) Breakdown Report: Transparent student accountability audit report detailing individual performance across the three objective weighted factors: Tasks Done (45%), Accepted Files (35%), and On-Time Delivery (20%), alongside historical daily gap metrics against the group average (25% threshold)."
            for r in p.runs:
                apply_font_georgia(r, 12.0)

    # -------------------------------------------------------------
    # 2. UPDATE TABLE 0 (Table 1: Factors) & TABLE 1 (Table 2: Members)
    # -------------------------------------------------------------
    # Table 0: Remove Peer Rating row (row 3)
    t0 = doc.tables[0]
    # Check if row 3 is Peer Rating
    if len(t0.rows) == 6:
        # row 0: Header
        # row 1: Tasks Done
        # row 2: Accepted Files
        # row 3: Peer Rating
        # row 4: On-Time Delivery
        # row 5: Total
        t0.rows[1].cells[1].text = "45%"
        t0.rows[2].cells[1].text = "35%"
        t0.rows[4].cells[1].text = "20%"
        
        # Delete row 3 (Peer Rating)
        tr = t0.rows[3]._tr
        tr.getparent().remove(tr)
        
    # Table 1: Remove Peer Rating Column (col 3)
    t1 = doc.tables[1]
    if len(t1.columns) == 6:
        # Col 0: Member, Col 1: Tasks Done, Col 2: Accepted Files, Col 3: Peer Rating, Col 4: On-Time Delivery, Col 5: CI
        # Values for 3 factors:
        # A: 0.90, 0.85, 0.90 -> 88.3
        # B: 0.80, 0.75, 0.80 -> 78.3
        # C: 0.70, 0.70, 0.60 -> 68.0
        # D: 0.20, 0.10, 0.30 -> 18.5
        # Avg: 63.3
        new_data = [
            ["Member", "Tasks Done (45%)", "Accepted Files (35%)", "On-Time Delivery (20%)", "CI"],
            ["A", "0.90", "0.85", "0.90", "88.3"],
            ["B", "0.80", "0.75", "0.80", "78.3"],
            ["C", "0.70", "0.70", "0.60", "68.0"],
            ["D", "0.20", "0.10", "0.30", "18.5"],
            ["Group average", "", "", "", "63.3"]
        ]
        
        # Remove cell 3 from each row
        for row in t1.rows:
            tc = row.cells[3]._tc
            tc.getparent().remove(tc)
            
        # Now update text in the 5 remaining columns
        for r_idx, row_vals in enumerate(new_data):
            for c_idx, val in enumerate(row_vals):
                t1.rows[r_idx].cells[c_idx].text = val

    # Table 2: Daily Check for Member D / N=5
    t2 = doc.tables[2]
    # Update Day 1-9 table values to match the 63.3 average
    t2_data = [
        ["Day", "Member CI", "Group average", "Gap", "Flagged?", "Counter", "Action"],
        ["1", "44", "63", "30.2%", "Yes", "1", ""],
        ["2", "42", "63", "33.3%", "Yes", "2", ""],
        ["3", "40", "64", "37.5%", "Yes", "3", ""],
        ["4", "52", "64", "18.8%", "No", "0", ""],
        ["5", "45", "65", "30.8%", "Yes", "1", ""],
        ["6", "43", "65", "33.8%", "Yes", "2", ""],
        ["7", "42", "66", "36.4%", "Yes", "3", ""],
        ["8", "41", "66", "37.9%", "Yes", "4", ""],
        ["9", "40", "67", "40.3%", "Yes", "5", "RED WARNING"]
    ]
    for r_idx, row_vals in enumerate(t2_data):
        if r_idx < len(t2.rows):
            for c_idx, val in enumerate(row_vals):
                t2.rows[r_idx].cells[c_idx].text = val

    # Table 11 (Table 12 in doc: Configurable settings)
    t11 = doc.tables[11]
    # Update CI weights row, remove Peer rating row
    peer_row_idx = -1
    for r_idx, row in enumerate(t11.rows):
        if "CI weights" in row.cells[0].text:
            row.cells[1].text = "45% / 35% / 20%"
        elif "Peer rating" in row.cells[0].text:
            peer_row_idx = r_idx
    if peer_row_idx != -1:
        tr = t11.rows[peer_row_idx]._tr
        tr.getparent().remove(tr)

    # -------------------------------------------------------------
    # 3. ENFORCE GEORGIA FONT ACROSS ALL PARAGRAPHS & RUNS
    # -------------------------------------------------------------
    for p in doc.paragraphs:
        if not p.text.strip():
            continue
        p_txt = p.text.strip()
        
        # Check if heading
        is_h1 = any(p_txt.startswith(x) for x in ["2.1 ", "2.2 ", "2.2.3 ", "3 ", "3.1 ", "3.2 ", "References"])
        is_h2 = any(p_txt.startswith(x) for x in ["2.1.1", "2.1.2", "2.1.3", "2.2.1", "2.2.2", "2.2.3.1", "2.2.3.2", "3.1.1", "3.1.2", "3.2.1"])
        is_h3 = any(p_txt.startswith(x) for x in ["2.1.3.1", "2.1.3.2", "2.2.1.1", "2.2.1.2", "2.2.2.1", "2.2.2.2", "2.2.2.3", "Table 13", "Table 14", "Table 15", "Table 16", "Table 17", "Table 18", "Forms Design", "Reports Design"])
        
        if is_h1:
            for r in p.runs:
                apply_font_georgia(r, size_pt=14.0, bold=True, color_rgb=RGBColor(0x1F, 0x4E, 0x79))
        elif is_h2:
            for r in p.runs:
                apply_font_georgia(r, size_pt=13.0, bold=True, color_rgb=RGBColor(0x2F, 0x55, 0x97))
        elif is_h3:
            for r in p.runs:
                apply_font_georgia(r, size_pt=12.0, bold=True)
        else:
            for r in p.runs:
                apply_font_georgia(r, size_pt=12.0)

    # -------------------------------------------------------------
    # 4. ENFORCE GEORGIA FONT ACROSS ALL TABLES
    # -------------------------------------------------------------
    for t_idx, t in enumerate(doc.tables):
        for r_idx, row in enumerate(t.rows):
            is_hdr = (r_idx == 0)
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.05
                    for r in p.runs:
                        apply_font_georgia(r, size_pt=10.5, bold=is_hdr)

    # Remove empty paragraphs
    i = len(doc.paragraphs) - 1
    while i >= 0:
        if not doc.paragraphs[i].text.strip() and not doc.paragraphs[i]._p.xpath('.//w:drawing'):
            p = doc.paragraphs[i]
            p._p.getparent().remove(p._p)
        i -= 1

    doc.save(output_path)
    print(f"Updated document successfully saved to: {output_path}")

if __name__ == "__main__":
    src = "/home/dagim82/.gemini/antigravity/brain/d2b1ea3b-8222-4231-bd81-d2c8b093e99e/.user_uploaded/media_1796041856278_2d765bac.docx"
    dst = "/home/dagim82/.gemini/antigravity/scratch/workfair/docs/WORKFAIR_Complete_SRS_and_SDS_Documentation.docx"
    fix_document(src, dst)
