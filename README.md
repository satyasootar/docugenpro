# DocuGen Pro: Q&A Document Generator

DocuGen Pro is a professional web-based tool designed to transform structured Q&A data into beautifully formatted Microsoft Word documents. It is built using **FastAPI** and **python-docx**, featuring a modern UI and optimized document styling for academic and professional use.

## ✨ Features

- **Automated TOC:** Generates a Table of Contents with a prompt to update fields on opening.
- **Precision Layout:** 
  - Uniform **13pt Arial** font for readability.
  - Strict **1cm margins** on all sides.
  - Multi-column support (Single or Two-column layout).
- **Clean Styling:** 
  - Professional black font (no blue headings).
  - Bold formatting for questions only.
  - Tight spacing between questions and answers.
- **Live Preview:** Instant visualization of document structure before generation.
- **Page Numbering:** Automatic page numbers in the footer.

## 🚀 Setup Instructions

### 1. Prerequisites
- Python 3.8 or higher installed on your system.

### 2. Clone and Navigate
Navigate to the project directory:
```powershell
cd "path/to/qa_app"
```

### 3. Create & Activate Virtual Environment
```powershell
# Create venv if not present
python -m venv venv

# Activate on Windows
.\venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

### 4. Install Dependencies
```powershell
pip install -r requirements.txt
```

## 🛠️ How to Run

Start the development server with:
```powershell
uvicorn main:app --reload
```
Once started, access the tool at: **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

## 📝 Usage Guide

1. **Input Data:** Paste your Q&A data into the text areas in JSON format.
   - **Example Format:**
     ```json
     [
       {
         "question": "What is the Hierarchy of Controls?",
         "answer": "The Hierarchy of Controls ranks risk measures from most to least effective: Elimination, Substitution, Engineering, Administrative, and PPE."
       }
     ]
     ```
2. **Adjust Settings:** Choose your layout (Single/Two Column) and font size.
3. **Generate:** Click "Generate Word Document".
4. **Open in Word:** When opening the `.docx` file, Word will ask: *"This document contains fields that may refer to other files. Do you want to update the fields...?"*. Click **YES** to generate the Table of Contents.

## 📂 Project Structure
- `main.py`: FastAPI backend & document logic.
- `static/`: Frontend assets (CSS/JS).
- `templates/`: HTML interface.
- `requirements.txt`: Python dependencies.
