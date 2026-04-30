from docx import Document
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = Document()
new_section = doc.add_section(WD_SECTION.NEW_PAGE)
sectPr = new_section._sectPr
cols = sectPr.xpath('./w:cols')
print("cols:", cols)
if not cols:
    print("Empty list! IndexError will happen.")
