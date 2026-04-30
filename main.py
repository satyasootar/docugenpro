import io
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION, WD_ORIENT

app = FastAPI(title="Q&A Document Generator")

def force_update_fields(doc):
    """Force Word to prompt for field updates (TOC) when opening the file."""
    element = doc.settings.element
    update_fields = OxmlElement('w:updateFields')
    update_fields.set(qn('w:val'), 'true')
    element.append(update_fields)


# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

class QAItem(BaseModel):
    question: str
    answer: str

class GenerateRequest(BaseModel):
    q2marks: List[QAItem] = []
    q6marks: List[QAItem] = []
    q16marks: List[QAItem] = []
    columns: int = 1
    fontSize: int = 13


def add_toc(paragraph):
    run = paragraph.add_run()
    fldChar = OxmlElement('w:fldChar')
    fldChar.set(qn('w:fldCharType'), 'begin')

    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'TOC \\o "1-3" \\h \\z \\u'

    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')

    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')

    run._r.append(fldChar)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

def add_page_number(run):
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')

    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"

    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')

    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')

    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

@app.get("/")
def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/generate-docx")
def generate_docx(req: GenerateRequest):
    doc = Document()
    
    # Configure Base Styles
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Arial'
    font.size = Pt(req.fontSize)
    font.color.rgb = RGBColor(0, 0, 0)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.space_before = Pt(0)

    # Heading 1 (Section Titles)
    h1_style = doc.styles['Heading 1']
    h1_font = h1_style.font
    h1_font.name = 'Arial'
    h1_font.size = Pt(req.fontSize)
    h1_font.bold = False
    h1_font.color.rgb = RGBColor(0, 0, 0)
    h1_style.paragraph_format.space_before = Pt(12)
    h1_style.paragraph_format.space_after = Pt(6)

    # Heading 2 (Questions)
    h2_style = doc.styles['Heading 2']
    h2_font = h2_style.font
    h2_font.name = 'Arial'
    h2_font.size = Pt(req.fontSize)
    h2_font.bold = True
    h2_font.color.rgb = RGBColor(0, 0, 0)
    h2_style.paragraph_format.space_before = Pt(10)
    h2_style.paragraph_format.space_after = Pt(2) # Minimal space between Q and A
    
    # Title
    title = doc.add_heading('Q&A Answer Book', 0)
    title_run = title.runs[0]
    title_run.font.size = Pt(req.fontSize + 4)
    title_run.font.color.rgb = RGBColor(0, 0, 0)
    title_run.font.bold = True
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    
    # TOC
    doc.add_heading('Table of Contents', 1)
    p_toc = doc.add_paragraph()
    p_toc.add_run("Note: Right click and select 'Update Field' to generate the Table of Contents in Word.\n\n")
    add_toc(p_toc)
    
    # Add page numbers and set margins for the first section
    section = doc.sections[0]
    section.top_margin = Cm(1)
    section.bottom_margin = Cm(1)
    section.left_margin = Cm(1)
    section.right_margin = Cm(1)
    
    footer = section.footer
    footer_para = footer.paragraphs[0]
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(footer_para.add_run())

    # Create a new section for the content to apply column layout independently
    new_section = doc.add_section(WD_SECTION.NEW_PAGE)
    new_section.top_margin = Cm(1)
    new_section.bottom_margin = Cm(1)
    new_section.left_margin = Cm(1)
    new_section.right_margin = Cm(1)
    
    if req.columns == 2:
        sectPr = new_section._sectPr
        cols = sectPr.xpath('./w:cols')[0]
        cols.set(qn('w:num'), '2')
        cols.set(qn('w:space'), '720') # 0.5 inch spacing


    def add_section_data(title_text, data):
        if not data:
            return
        doc.add_heading(title_text, 1)
        for i, item in enumerate(data, 1):
            h2 = doc.add_heading(f"{item.question}", 2)
            p = doc.add_paragraph(item.answer)

    add_section_data("2 Marks Questions", req.q2marks)
    add_section_data("6 Marks Questions", req.q6marks)
    add_section_data("16 Marks Questions", req.q16marks)
    
    # Force update fields and save to buffer
    force_update_fields(doc)
    buffer = io.BytesIO()
    doc.save(buffer)
    from fastapi import Response
    
    return Response(
        content=buffer.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=generated_qa_book.docx"}
    )
