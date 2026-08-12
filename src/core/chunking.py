"""
src/core/chunking.py - different chunking strategies for different JARVIS knowledge types.

This directly demonstrates the course's Ingestion & Chunking lesson along two axes at
once: content STRUCTURE differs (a joke vs. a procedure needs a different split), and
file FORMAT differs (plain text, Markdown, JSON, CSV, and HTML each need their own
parser before you can even think about chunking). Each function below returns a list of
(text, metadata) chunks.
"""

import csv
import json
import os
import re

from config.settings import settings

DOCUMENTS_DIR = settings.DOCUMENTS_DIR


def _read(filename):
    path = os.path.join(DOCUMENTS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _strip_comments(text):
    """Remove the '# ...' explanatory comment lines at the top of each doc file."""
    return "\n".join(line for line in text.splitlines() if not line.strip().startswith("#"))


def chunk_by_sentence(filename, doc_type):
    """One-liner / sentence-level chunking - for humor & personality lines.
    Each quip must stand alone; mixing several into one chunk would dilute retrieval."""
    text = _strip_comments(_read(filename))
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return [(line, {"doc_type": doc_type, "source": filename, "strategy": "sentence"}) for line in lines]


def chunk_by_markdown_header(filename, doc_type):
    """Markdown header-aware chunking - for mission debriefs.
    Splits on '## ' section boundaries so a mission's outcome and lessons-learned never
    get separated from its heading, no matter how many bullets sit underneath it."""
    text = _read(filename)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)  # strip markdown-style comments
    sections = re.split(r"\n(?=## )", text.strip())
    chunks = []
    for section in sections:
        section = section.strip()
        if not section or section.startswith("# "):
            continue  # the lone H1 title (no leading "## ") isn't a mission of its own
        title_match = re.match(r"##\s*(.+)", section)
        title = title_match.group(1).strip() if title_match else "Untitled mission"
        flat = re.sub(r"\s+", " ", section).strip()
        chunks.append((flat, {"doc_type": doc_type, "source": filename, "strategy": "markdown_header", "title": title}))
    return chunks


def chunk_by_json_record(filename, doc_type):
    """Structured JSON chunking - for the allies directory.
    Parses with json.load (never regex/text-split JSON) so one array element always
    becomes exactly one chunk, with every field represented and none silently dropped."""
    records = json.loads(_read(filename))
    chunks = []
    for record in records:
        name = record.get("name", "Unknown")
        fields = "; ".join(f"{k.replace('_', ' ').capitalize()}: {v}" for k, v in record.items() if k != "name")
        flat = f"{name} - {fields}"
        chunks.append((flat, {"doc_type": doc_type, "source": filename, "strategy": "json_record", "name": name}))
    return chunks


def chunk_by_csv_row(filename, doc_type):
    """Row-level CSV chunking for Shinchan school activities.
    Uses csv.DictReader so each value stays correctly associated
    with its column header. Each CSV row becomes one RAG chunk.
    """
    path = os.path.join(DOCUMENTS_DIR, filename)
    chunks = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fields = []
            for key, value in row.items():
                if value is not None and str(value).strip():
                    fields.append(
                        f"{key.replace('_', ' ').capitalize()}: {str(value).strip()}"
                    )
            flat = "; ".join(fields)
            chunks.append(
                (
                    flat,
                    {
                        "doc_type": doc_type,
                        "source": filename,
                        "strategy": "csv_row",
                    },
                )
            )
    return chunks


def chunk_by_html_section(filename, doc_type):
    """HTML tag-aware chunking - for the protocol manual.
    Splits on <section> boundaries and strips markup, so retrieval returns clean prose
    (never raw tags) and a section is never cut off mid-<ul>."""
    text = _read(filename)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)  # strip HTML comments first
    sections = re.findall(r"<section>(.*?)</section>", text, flags=re.DOTALL)
    chunks = []
    for section in sections:
        title_match = re.search(r"<h2>(.*?)</h2>", section, flags=re.DOTALL)
        title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else "Untitled protocol"
        clean = re.sub(r"<[^>]+>", " ", section)
        clean = re.sub(r"\s+", " ", clean).strip()
        chunks.append((clean, {"doc_type": doc_type, "source": filename, "strategy": "html_section", "title": title}))
    return chunks


# The actual ingestion plan: which file uses which strategy, matching the course's cheat sheet.
# The actual ingestion plan: which file uses which strategy.
INGESTION_PLAN = [
    (chunk_by_sentence, "shinchan_personality.txt", "shinchan_personality"),
    (chunk_by_json_record, "shinchan_characters.json", "shinchan_characters"),
    (chunk_by_csv_row, "school_activities.csv", "school_activities"),
    (chunk_by_markdown_header, "shinchan_adventures.md", "shinchan_adventures"),
    (chunk_by_html_section, "shinchan_guidelines.html", "shinchan_guidelines"),
]


def build_all_chunks():
    """Runs the full ingestion plan and returns every (text, metadata) chunk across all doc types."""
    all_chunks = []
    for chunk_fn, filename, doc_type in INGESTION_PLAN:
        chunks = chunk_fn(filename, doc_type)
        all_chunks.extend(chunks)
        print(f"  {filename:<22} -> {chunk_fn.__name__:<20} -> {len(chunks)} chunks")
    return all_chunks
