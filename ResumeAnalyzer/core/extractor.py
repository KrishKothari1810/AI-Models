import fitz  # PyMuPDF
import pytesseract
from pdf2image import convert_from_bytes
import io
from utils.logger import get_logger

logger = get_logger(__name__)

# Explicitly set the path for Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str | None:
    """
    Extracts text from a given PDF file in memory.
    If standard text extraction yields no text (e.g., scanned PDF),
    it falls back to Tesseract OCR.
    """
    logger.info(f"Extracting text from PDF bytes (size: {len(pdf_bytes)})...")
    try:
        # Open the PDF from an in-memory byte stream
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as e:
        logger.error(f"Error opening pdf file from bytes: {e}")
        return None

    text_content = ""
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        
        # 'sort=True' tells PyMuPDF to read the text based on visual coordinates 
        # (top-to-bottom, left-to-right) instead of the internal PDF stream order.
        page_text = page.get_text("text", sort=True) 
        text_content += page_text + "\n"
        
    doc.close()

    if not text_content.strip():
        logger.info("No text found using standard PyMuPDF. Falling back to OCR...")
        try:
            # Explicitly provide the poppler path
            poppler_bin_path = r"C:\Users\krish\AppData\Local\Microsoft\WinGet\Packages\oschwartz10612.Poppler_Microsoft.Winget.Source_8wekyb3d8bbwe\poppler-25.07.0\Library\bin"
            images = convert_from_bytes(pdf_bytes, poppler_path=poppler_bin_path)
            ocr_text = ""
            for i, image in enumerate(images):
                logger.debug(f"Running OCR on page {i+1}...")
                page_text = pytesseract.image_to_string(image)
                ocr_text += page_text + "\n"
            text_content = ocr_text
        except Exception as e:
            logger.error(f"Error during OCR extraction: {e}")
            return None

    return text_content
