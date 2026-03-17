from fastapi import APIRouter, UploadFile, File, HTTPException
from core.extractor import extract_text_from_pdf_bytes
from core.cleaner import clean_extracted_text
from utils.logger import get_logger
from config.enums import ProcessingStatus

logger = get_logger(__name__)
router = APIRouter()

@router.post("/extract-resume/")
async def extract_resume(file: UploadFile = File(...)):
    """
    Endpoint to handle PDF resume uploads.
    Extracts and cleans text from the uploaded PDF.
    """
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    try:
        contents = await file.read()
        logger.info(f"Received file upload: {file.filename}")
        
        raw_text = extract_text_from_pdf_bytes(contents)
        if raw_text is None:
            raise HTTPException(status_code=500, detail="Failed to parse PDF file.")
            
        clean_text = clean_extracted_text(raw_text)
        
        return {
            "filename": file.filename,
            "status": ProcessingStatus.SUCCESS,
            "extracted_text": clean_text
        }
    except Exception as e:
        logger.error(f"Error processing upload {file.filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
