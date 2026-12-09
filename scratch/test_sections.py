import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = docx.Document()

# Section 1: Title and Certificate
sec1 = doc.sections[0]
sec1.footer.is_linked_to_previous = False
# No footer content in sec1
p1 = doc.add_paragraph("Title Page")
doc.add_page_break()
p2 = doc.add_paragraph("Certificate Page")

# Section 2: Front Matter (Roman numerals i, ii, ...)
sec2 = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
sec2.footer.is_linked_to_previous = False
pgNum2 = OxmlElement('w:pgNumType')
pgNum2.set(qn('w:fmt'), 'lowerRoman')
pgNum2.set(qn('w:start'), '1')
sec2._sectPr.append(pgNum2)

p_foot2 = sec2.footer.paragraphs[0]
p_foot2.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = p_foot2.add_run()
for char, text in [('begin', None), (None, 'PAGE'), ('separate', None), ('end', None)]:
    if char:
        f = OxmlElement('w:fldChar')
        f.set(qn('w:fldCharType'), char)
        run2._r.append(f)
    elif text:
        instr = OxmlElement('w:instrText')
        instr.set(qn('xml:space'), 'preserve')
        instr.text = text
        run2._r.append(instr)

doc.add_paragraph("Contents (Page i)")
doc.add_page_break()
doc.add_paragraph("Acknowledgements (Page ii)")

# Section 3: Main Body (Arabic numerals 1, 2, ...)
sec3 = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
sec3.footer.is_linked_to_previous = False
pgNum3 = OxmlElement('w:pgNumType')
pgNum3.set(qn('w:fmt'), 'decimal')
pgNum3.set(qn('w:start'), '1')
sec3._sectPr.append(pgNum3)

p_foot3 = sec3.footer.paragraphs[0]
p_foot3.alignment = WD_ALIGN_PARAGRAPH.CENTER
run3 = p_foot3.add_run()
for char, text in [('begin', None), (None, 'PAGE'), ('separate', None), ('end', None)]:
    if char:
        f = OxmlElement('w:fldChar')
        f.set(qn('w:fldCharType'), char)
        run3._r.append(f)
    elif text:
        instr = OxmlElement('w:instrText')
        instr.set(qn('xml:space'), 'preserve')
        instr.text = text
        run3._r.append(instr)

doc.add_paragraph("Chapter 1 Introduction (Page 1)")
doc.save('scratch/test_sec_out.docx')
print("3-section test succeeded!")
