import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document()
table = doc.add_table(rows=2, cols=2)
# test shading
shading = parse_xml(r'<w:shd {} w:fill="F2F2F2"/>'.format(nsdecls('w')))
table.cell(0, 0)._tc.get_or_add_tcPr().append(shading)
doc.save('scratch/test_helper.docx')
print("Helper test passed!")
