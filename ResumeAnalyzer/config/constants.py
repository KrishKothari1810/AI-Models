import re

# File Paths
DEFAULT_DATA_DIR = "data"

# Pre-compiled Regex patterns for text cleaning
CLEANING_PATTERNS = {
    # Match multiple newlines (3 or more)
    'multiple_newlines': re.compile(r'\n{3,}'),
    # Match common bullet point characters found in PDF resumes
    'bullet_points': re.compile(r'[•·▪\uf0b7]'),
    # Match multiple spaces that are often artifacts of extraction
    'multiple_spaces': re.compile(r' {2,}'),
}
