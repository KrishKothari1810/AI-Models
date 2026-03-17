import os
import json
import sys
from pathlib import Path

# Add the parent directory to sys.path so we can import from core
current_dir = Path(__file__).resolve().parent
parent_dir = current_dir.parent
sys.path.append(str(parent_dir))

from core.extractor import extract_text_from_pdf_bytes
from core.cleaner import clean_extracted_text
from utils.logger import get_logger

logger = get_logger(__name__)

RAW_RESUMES_DIR = parent_dir / "data" / "raw_resumes"
OUTPUT_JSON_FILE = parent_dir / "data" / "label_studio_import.json"

def process_resumes():
    """Reads all PDFs, extracts clean text, and saves to Label Studio JSON format."""
    
    if not RAW_RESUMES_DIR.exists():
        logger.error(f"Directory {RAW_RESUMES_DIR} does not exist. Please create it and add PDF resumes.")
        return

    pdf_files = list(RAW_RESUMES_DIR.glob("*.pdf"))
    if not pdf_files:
        logger.warning(f"No PDF files found in {RAW_RESUMES_DIR}.")
        return

    logger.info(f"Found {len(pdf_files)} PDF resumes. Processing...")
    
    tasks = []
    
    for pdf_path in pdf_files:
        try:
            with open(pdf_path, 'rb') as f:
                pdf_bytes = f.read()
                
            raw_text = extract_text_from_pdf_bytes(pdf_bytes)
            if not raw_text:
                logger.warning(f"Failed to extract text from {pdf_path.name}")
                continue
                
            clean_text = clean_extracted_text(raw_text)
            
            # Label studio expects data in a specific format for text annotation
            tasks.append({
                "data": {
                    "text": clean_text
                }
            })
            
            logger.info(f"Successfully processed {pdf_path.name}")
            
        except Exception as e:
            logger.error(f"Error processing {pdf_path.name}: {e}")

    # Write the output to a JSON file
    OUTPUT_JSON_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)
        
    logger.info(f"Finished processing. Saved {len(tasks)} tasks to {OUTPUT_JSON_FILE}")
    logger.info("You can now import this file into Label Studio.")

if __name__ == "__main__":
    process_resumes()
