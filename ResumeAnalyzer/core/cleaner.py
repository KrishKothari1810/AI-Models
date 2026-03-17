from config.constants import CLEANING_PATTERNS
from utils.logger import get_logger

logger = get_logger(__name__)

def clean_extracted_text(raw_text: str) -> str:
    """
    Cleans raw extracted text from a PDF, removing excessive whitespace, 
    weird bullet points, and other artifacts.
    """
    logger.info("Cleaning raw extracted text...")
    
    # Remove special bullet points and replace with standard hyphen or remove
    text = CLEANING_PATTERNS['bullet_points'].sub("-", raw_text)
    
    # Remove excessive spaces
    text = CLEANING_PATTERNS['multiple_spaces'].sub(" ", text)
    
    # Remove more than 2 consecutive newlines, reducing to double newline
    text = CLEANING_PATTERNS['multiple_newlines'].sub("\n\n", text)
    
    # Split the text by lines and strip each line
    lines = text.split('\n')
    cleaned_lines = [line.strip() for line in lines if line.strip() != '']
    
    return "\n".join(cleaned_lines)
