---
description: Enforce constants file pattern for all static strings, regex patterns, and data dictionaries
---

# Constants File Rule

**This rule applies to ALL code generation in this project.**

## Core Rule

**Never write static strings, regex patterns, data dictionaries, keyword lists, or message strings directly in logic files.** Always define them in a dedicated constants file under `config/` and import them.

## What Must Go in Constants Files

1. **Message strings** — log messages, UI text, error messages, user-facing output
2. **Regex patterns** — all compiled `re.compile(...)` patterns
3. **Data dictionaries and sets** — keyword lists, known values, lookup tables
4. **Configuration values** — thresholds, default values, feature flags
5. **Label / enum values** — entity labels, status codes, category names
6. **API metadata** — model versions, field names, type identifiers

## Where to Put Constants

- Use existing constants files in `config/` (e.g., `config/constants.py`, `config/labeler_constants.py`)
- If a new module needs its own constants, create `config/<module_name>_constants.py`
- Group related constants together with section headers

## File Structure Pattern

```
config/
  constants.py              # Shared project-wide constants
  labeler_constants.py      # Auto-labeler specific constants
  <module>_constants.py     # New module-specific constants

scripts/
  auto_labeler.py           # Logic only — imports from config/
```

## Code Pattern

### ❌ Wrong — static strings inline
```python
def process():
    print("[INFO] Processing started")
    pattern = re.compile(r"\d{4}-\d{2}-\d{2}")
    skills = {"python", "java", "docker"}
```

### ✅ Correct — import from constants
```python
from config.module_constants import (
    MSG_PROCESSING_STARTED,
    DATE_PATTERN,
    SKILLS,
)

def process():
    print(MSG_PROCESSING_STARTED)
    match = DATE_PATTERN.search(text)
```

## Naming Conventions

- **Messages**: `MSG_<CONTEXT>_<ACTION>` (e.g., `MSG_SPACY_LOADED`, `MSG_SUMMARY_TOTAL`)
- **Regex patterns**: `<ENTITY>_PATTERN` (e.g., `EMAIL_PATTERN`, `DEGREE_PATTERN`)
- **Data sets**: `<PLURAL_NOUN>` (e.g., `SKILLS`, `KNOWN_COMPANIES`, `US_STATES`)
- **Keyword lists**: `<ENTITY>_KEYWORDS` (e.g., `ROLE_KEYWORDS`, `CERTIFICATION_KEYWORDS`)
- **Config values**: `<CONTEXT>_<SETTING>` (e.g., `MODEL_VERSION`, `LS_FROM_NAME`)
