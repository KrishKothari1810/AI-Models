"""
Auto-Labeling Script for Resume NER Data
=========================================

Pre-annotates resume text with 9 entity labels:
  - SKILL          : Technical skills, tools, languages, frameworks, platforms
  - ROLE           : Job titles (e.g., "DevOps Engineer", "Data Scientist")
  - EXPERIENCE     : Work experience blocks (date ranges + role + description)
  - EDUCATION      : Education entries (degrees, institutions, graduation dates)
  - Company        : Organization / company names
  - NAME           : Person's name (typically at the top of the resume)
  - CONTACT        : Email, phone number, LinkedIn URL, website, address
  - CERTIFICATION  : Professional certifications (AWS, Azure, RHCE, etc.)
  - LOCATION       : City, state, country mentions

Outputs Label Studio pre-annotation JSON so you can review and correct
instead of labeling from scratch.

Usage:
    python scripts/auto_labeler.py
"""

import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths & project setup
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
sys.path.append(str(PROJECT_DIR))

INPUT_FILE  = PROJECT_DIR / "data" / "label_studio_import.json"
OUTPUT_FILE = PROJECT_DIR / "data" / "label_studio_preannotated.json"

# ---------------------------------------------------------------------------
# Import all constants from config
# ---------------------------------------------------------------------------
from config.labeler_constants import (
    # Messages
    MSG_SPACY_LOADED, MSG_SPACY_UNAVAIL,
    MSG_READING_TASKS, MSG_FOUND_TASKS, MSG_PROGRESS,
    MSG_COMPLETE_TITLE, MSG_SUMMARY_TOTAL, MSG_SUMMARY_PREDS,
    MSG_SUMMARY_ANNS, MSG_SUMMARY_HDR, MSG_SUMMARY_LABEL,
    MSG_OUTPUT_SAVED, MSG_IMPORT_HINT,
    # Label Studio metadata
    MODEL_VERSION, LS_FROM_NAME, LS_TO_NAME, LS_TYPE,
    ALL_LABELS, LABEL_PRIORITY,
    # Data dictionaries
    SKILLS, KNOWN_COMPANIES, SECTION_HEADERS,
    # Compiled regex patterns
    SKILL_PATTERN, ROLE_PATTERN,
    COMPANY_REGEX, ORG_SUFFIX_PATTERN,
    INSTITUTION_FILTER_PATTERN, ORG_LOCATION_FILTER_PATTERN,
    DEGREE_PATTERN, INSTITUTION_PATTERN,
    DATE_RANGE_PATTERN,
    NAME_DIGIT_PATTERN, NAME_CONTACT_PATTERN, NAME_TITLE_CASE_PATTERN,
    EMAIL_PATTERN, PHONE_PATTERN, LINKEDIN_PATTERN,
    CERTIFICATION_PATTERN, LOCATION_PATTERN,
)

# ---------------------------------------------------------------------------
# Optional spaCy setup  (graceful fallback if torch/spaCy broken)
# ---------------------------------------------------------------------------
nlp = None
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    print(MSG_SPACY_LOADED)
except Exception:
    print(MSG_SPACY_UNAVAIL)


# ============================================================================
#  ANNOTATION ENGINE
# ============================================================================

def find_skills(text):
    """Find all skill mentions in text."""
    annotations = []
    seen = set()
    for match in SKILL_PATTERN.finditer(text):
        key = (match.start(), match.end())
        if key not in seen:
            seen.add(key)
            annotations.append({
                "start": match.start(),
                "end": match.end(),
                "text": match.group(),
                "label": "SKILL",
            })
    return annotations


def find_roles(text):
    """Find job-title / role mentions."""
    annotations = []
    for match in ROLE_PATTERN.finditer(text):
        matched = match.group().strip()
        if len(matched) < 4:
            continue
        annotations.append({
            "start": match.start(),
            "end": match.start() + len(matched),
            "text": matched,
            "label": "ROLE",
        })
    return annotations


def find_companies(text):
    """Detect company names via regex dictionary + org-suffix patterns + optional spaCy."""
    annotations = []
    seen_spans = set()

    # 1) Known-company dictionary
    for match in COMPANY_REGEX.finditer(text):
        span = (match.start(), match.end())
        if span not in seen_spans:
            seen_spans.add(span)
            annotations.append({
                "start": match.start(),
                "end": match.end(),
                "text": match.group(),
                "label": "Company",
            })

    # 2) Org-suffix heuristic (catches "Xyz Inc.", "Abc Technologies LLC", etc.)
    for match in ORG_SUFFIX_PATTERN.finditer(text):
        span = (match.start(), match.end())
        name = match.group().strip()
        if INSTITUTION_FILTER_PATTERN.search(name):
            continue
        if len(name) < 4:
            continue
        if span not in seen_spans:
            seen_spans.add(span)
            annotations.append({
                "start": match.start(),
                "end": match.end(),
                "text": name,
                "label": "Company",
            })

    # 3) spaCy ORG entities (if available)
    if nlp is not None:
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ == "ORG":
                name = ent.text.strip()
                if len(name) < 2:
                    continue
                if name.lower() in SKILLS and name.lower() not in KNOWN_COMPANIES:
                    continue
                span = (ent.start_char, ent.end_char)
                if span not in seen_spans:
                    seen_spans.add(span)
                    annotations.append({
                        "start": ent.start_char,
                        "end": ent.end_char,
                        "text": name,
                        "label": "Company",
                    })

    return annotations


def find_education(text):
    """Find education-related spans: degrees and institutions."""
    annotations = []

    for match in DEGREE_PATTERN.finditer(text):
        matched = match.group().strip()
        if len(matched) < 3:
            continue
        annotations.append({
            "start": match.start(),
            "end": match.start() + len(matched),
            "text": matched,
            "label": "EDUCATION",
        })

    for match in INSTITUTION_PATTERN.finditer(text):
        matched = match.group().strip()
        if len(matched) < 5:
            continue
        annotations.append({
            "start": match.start(),
            "end": match.start() + len(matched),
            "text": matched,
            "label": "EDUCATION",
        })

    return annotations


def find_experience(text):
    """Find experience entries by detecting date ranges and their context."""
    annotations = []
    lines = text.split("\n")
    char_offset = 0

    for line in lines:
        date_match = DATE_RANGE_PATTERN.search(line)
        if date_match:
            start = char_offset
            end = char_offset + len(line)
            annotations.append({
                "start": start,
                "end": end,
                "text": line.strip(),
                "label": "EXPERIENCE",
            })
        char_offset += len(line) + 1

    return annotations


def find_name(text):
    """Detect the person's name — usually in the first few lines."""
    annotations = []
    lines = text.split("\n")

    # Strategy 1: Check the first 3 non-empty lines for a short, title-cased name
    char_offset = 0
    checked = 0
    for line in lines:
        stripped = line.strip()
        if not stripped:
            char_offset += len(line) + 1
            continue
        if checked >= 3:
            break
        checked += 1

        if (
            len(stripped) < 40
            and not NAME_DIGIT_PATTERN.search(stripped)
            and stripped.lower() not in SECTION_HEADERS
            and not NAME_CONTACT_PATTERN.search(stripped)
            and NAME_TITLE_CASE_PATTERN.match(stripped)
        ):
            annotations.append({
                "start": char_offset + (len(line) - len(line.lstrip())),
                "end": char_offset + len(line.rstrip()),
                "text": stripped,
                "label": "NAME",
            })
            break

        char_offset += len(line) + 1

    # Strategy 2: spaCy PERSON entities in first 200 chars (if spaCy available)
    if not annotations and nlp is not None:
        doc = nlp(text[:200])
        for ent in doc.ents:
            if ent.label_ == "PERSON" and len(ent.text.strip()) > 3:
                annotations.append({
                    "start": ent.start_char,
                    "end": ent.end_char,
                    "text": ent.text.strip(),
                    "label": "NAME",
                })
                break

    return annotations


def find_contact(text):
    """Detect contact information: email, phone, LinkedIn."""
    annotations = []
    seen_spans = set()

    for match in EMAIL_PATTERN.finditer(text):
        span = (match.start(), match.end())
        if span not in seen_spans:
            seen_spans.add(span)
            annotations.append({
                "start": match.start(),
                "end": match.end(),
                "text": match.group(),
                "label": "CONTACT",
            })

    for match in PHONE_PATTERN.finditer(text):
        phone = match.group().strip()
        if len(phone) < 7:
            continue
        span = (match.start(), match.end())
        if span not in seen_spans:
            seen_spans.add(span)
            annotations.append({
                "start": match.start(),
                "end": match.end(),
                "text": phone,
                "label": "CONTACT",
            })

    for match in LINKEDIN_PATTERN.finditer(text):
        span = (match.start(), match.end())
        if span not in seen_spans:
            seen_spans.add(span)
            annotations.append({
                "start": match.start(),
                "end": match.end(),
                "text": match.group(),
                "label": "CONTACT",
            })

    return annotations


def find_certifications(text):
    """Detect professional certifications."""
    annotations = []
    for match in CERTIFICATION_PATTERN.finditer(text):
        matched = match.group().strip()
        if len(matched) < 3:
            continue
        annotations.append({
            "start": match.start(),
            "end": match.start() + len(matched),
            "text": matched,
            "label": "CERTIFICATION",
        })
    return annotations


def find_locations(text):
    """Detect location mentions (City, State patterns)."""
    annotations = []
    for match in LOCATION_PATTERN.finditer(text):
        matched = match.group().strip()
        if len(matched) < 4:
            continue
        if ORG_LOCATION_FILTER_PATTERN.search(matched):
            continue
        annotations.append({
            "start": match.start(),
            "end": match.start() + len(matched),
            "text": matched,
            "label": "LOCATION",
        })
    return annotations


# ============================================================================
#  OVERLAP RESOLUTION
# ============================================================================

def resolve_overlaps(annotations):
    """Remove overlapping annotations — higher-priority / longer spans win."""
    if not annotations:
        return []

    annotations.sort(
        key=lambda a: (LABEL_PRIORITY.get(a["label"], 0), a["end"] - a["start"]),
        reverse=True,
    )

    kept = []
    for ann in annotations:
        overlaps = False
        for existing in kept:
            if ann["start"] < existing["end"] and ann["end"] > existing["start"]:
                overlaps = True
                break
        if not overlaps:
            kept.append(ann)

    kept.sort(key=lambda a: a["start"])
    return kept


# ============================================================================
#  LABEL STUDIO FORMATTER
# ============================================================================

def to_label_studio_prediction(annotations):
    """Convert annotations to Label Studio prediction format."""
    results = []
    for i, ann in enumerate(annotations):
        results.append({
            "id": f"auto_{i}",
            "from_name": LS_FROM_NAME,
            "to_name": LS_TO_NAME,
            "type": LS_TYPE,
            "value": {
                "start": ann["start"],
                "end":   ann["end"],
                "text":  ann["text"],
                "labels": [ann["label"]],
            },
        })
    return {
        "model_version": MODEL_VERSION,
        "result": results,
    }


# ============================================================================
#  MAIN
# ============================================================================

def annotate_resume(text):
    """Run all detectors on a single resume text, resolve overlaps."""
    all_annotations = []
    all_annotations.extend(find_name(text))
    all_annotations.extend(find_contact(text))
    all_annotations.extend(find_skills(text))
    all_annotations.extend(find_roles(text))
    all_annotations.extend(find_companies(text))
    all_annotations.extend(find_education(text))
    all_annotations.extend(find_experience(text))
    all_annotations.extend(find_certifications(text))
    all_annotations.extend(find_locations(text))
    return resolve_overlaps(all_annotations)


def main():
    print(MSG_READING_TASKS.format(path=INPUT_FILE))

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    print(MSG_FOUND_TASKS.format(count=len(tasks)))

    label_counts = {}
    tasks_with_predictions = 0
    total_annotations = 0

    output_tasks = []
    for i, task in enumerate(tasks):
        text = task.get("data", {}).get("text", "")
        if not text:
            output_tasks.append(task)
            continue

        annotations = annotate_resume(text)

        for ann in annotations:
            label_counts[ann["label"]] = label_counts.get(ann["label"], 0) + 1
        total_annotations += len(annotations)

        if annotations:
            tasks_with_predictions += 1

        output_task = dict(task)
        output_task["predictions"] = [to_label_studio_prediction(annotations)]
        output_tasks.append(output_task)

        if (i + 1) % 25 == 0:
            print(MSG_PROGRESS.format(done=i + 1, total=len(tasks)))

    # Write output
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output_tasks, f, indent=2, ensure_ascii=False)

    # Summary
    print(f"\n{'='*50}")
    print(MSG_COMPLETE_TITLE)
    print(f"{'='*50}")
    print(MSG_SUMMARY_TOTAL.format(count=len(tasks)))
    print(MSG_SUMMARY_PREDS.format(count=tasks_with_predictions))
    print(MSG_SUMMARY_ANNS.format(count=total_annotations))
    print(MSG_SUMMARY_HDR)
    for label in ALL_LABELS:
        count = label_counts.get(label, 0)
        print(MSG_SUMMARY_LABEL.format(label=label, count=count))
    print(MSG_OUTPUT_SAVED.format(path=OUTPUT_FILE))
    print(MSG_IMPORT_HINT)


if __name__ == "__main__":
    main()
