"""Build Word document from YAML content and config."""

from __future__ import annotations

import re
from pathlib import Path

import yaml
from docx import Document

from src.footnotes import FootnoteManager
from src.page_setup import configure_page
from src.sections.abstract_block import add_abstract_block
from src.sections.body import add_body_paragraph
from src.sections.heading import (
    HeadingCounter,
    add_heading1,
    add_heading2,
    add_heading3,
)
from src.sections.references import add_references
from src.sections.title_block import add_title_block


def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def count_chinese_chars(text: str) -> int:
    """Count CJK characters in text."""
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def collect_body_text(content: dict) -> str:
    parts: list[str] = []
    for section in content.get("sections", []):
        if section.get("type") == "paragraph":
            parts.append(section.get("text", ""))
    return "".join(parts)


def build_document(config: dict, content: dict) -> Document:
    document = Document()
    configure_page(document)

    author_name = config.get("author_name", "") or ""
    student_id = config.get("student_id", "") or ""

    add_title_block(
        document,
        content.get("title", ""),
        content.get("subtitle") or None,
        author_name,
        student_id,
    )
    add_abstract_block(
        document,
        content.get("abstract", ""),
        content.get("keywords", []),
    )

    footnotes_data: list[dict] = content.get("footnotes", [])
    footnote_manager = FootnoteManager(document)
    heading_counter = HeadingCounter()

    for section in content.get("sections", []):
        section_type = section.get("type", "paragraph")
        text = section.get("text", "")

        if section_type == "heading1":
            add_heading1(document, heading_counter, text)
        elif section_type == "heading2":
            add_heading2(document, heading_counter, text)
        elif section_type == "heading3":
            add_heading3(document, heading_counter, text)
        elif section_type == "paragraph":
            cite_ids = section.get("cites", [])
            fn_texts = []
            for cite_id in cite_ids:
                idx = cite_id - 1
                if 0 <= idx < len(footnotes_data):
                    fn_texts.append(footnotes_data[idx].get("text", ""))
            add_body_paragraph(document, text, footnote_manager, fn_texts or None)
        elif section_type == "page_break":
            document.add_page_break()
            footnote_manager.mark_new_page()

    add_references(document, content.get("references", []))
    return document


def build_from_files(config_path: Path, content_path: Path) -> Document:
    config = load_yaml(config_path)
    content = load_yaml(content_path)
    return build_document(config, content)
