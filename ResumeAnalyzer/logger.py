from docx import Document
from docx.shared import Inches
import os
from datetime import datetime

DOC_PATH = "Resume_Analyzer_Project_Log.docx"

def initialize_doc():
    doc = Document()
    doc.add_heading('Resume Analyzer - Project Development Log', 0)
    doc.add_paragraph('This document serves as the official project tracking and presentation log for the AI Resume Analyzer project developed over 3 months.')
    doc.save(DOC_PATH)
    return doc

def add_log_entry(date_str, title, details):
    if os.path.exists(DOC_PATH):
        try:
            doc = Document(DOC_PATH)
        except Exception as e:
            print(f"Error opening existing doc, creating new one: {e}")
            doc = initialize_doc()
    else:
        doc = initialize_doc()
        
    doc.add_heading(f"Date: {date_str} - {title}", level=2)
    
    for detail in details:
        doc.add_paragraph(detail, style='List Bullet')
        
    # Add a little space between daily logs
    doc.add_paragraph("")
    
    doc.save(DOC_PATH)
    print(f"Successfully appended log entry: '{title}' to {DOC_PATH}")

if __name__ == "__main__":
    import sys
    
    # If run directly with arguments, it can act as a CLI logger
    if len(sys.argv) > 1 and sys.argv[1] == "init":
        # Initial entries based on today's date
        today = datetime.now().strftime("%Y-%m-%d")
        
        add_log_entry(
            today, 
            "Project Initialization and Environment Setup", 
            [
                "Created a 3-month accelerated timeline and saved it as a CSV (Resume_Analyzer_3_Month_Timeline.csv).",
                "Designed the PostgreSQL backend database schema (backend_setup.sql) with structured tables for candidates, resumes, skills, experience, and education.",
                "Initialized Python virtual environment.",
                "Installed core machine learning and backend dependencies: PyTorch, Transformers, FastApi, Uvicorn, and PyMuPDF.",
                "Set up internal project task tracking in a markdown checklist."
            ]
        )
        
        add_log_entry(
            today,
            "Documentation & Parser Setup",
            [
                "Transitioned from markdown-only logging to a formal Word document (.docx) using python-docx to maintain a highly detailed, day-by-day presentation log.",
                "Created a Python utility to programmatically append detailed daily development logs to the Word document.",
                "Wrote the initial PDF extraction script (parse_resume.py) utilizing PyMuPDF (fitz) to extract raw text logic while ignoring unreadable metadata."
            ]
        )
    else:
        print("Usage: python logger.py init")
