from enum import Enum

class EntityLabel(str, Enum):
    """Enumeration for structured data extraction targets later in the pipeline."""
    SKILL = "SKILL"
    EXPERIENCE = "EXPERIENCE"
    EDUCATION = "EDUCATION"
    NAME = "NAME"
    CONTACT = "CONTACT"

class ProcessingStatus(str, Enum):
    """Enumeration for the state of PDF processing."""
    SUCCESS = "SUCCESS"
    ERROR = "ERROR"
