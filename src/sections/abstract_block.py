"""Abstract and keywords block."""

from docx.document import Document

from src.page_setup import set_single_line_spacing
from src.styles import add_styled_run, style_body_run


def validate_abstract(abstract: str) -> None:
    if len(abstract) > 300:
        raise ValueError(f"摘要超过300字（当前{len(abstract)}字）")


def validate_keywords(keywords: list[str]) -> None:
    if not (3 <= len(keywords) <= 5):
        raise ValueError(f"关键词应为3—5个（当前{len(keywords)}个）")


def add_abstract_block(
    document: Document, abstract: str, keywords: list[str]
) -> None:
    validate_abstract(abstract)
    validate_keywords(keywords)

    p_label = document.add_paragraph()
    set_single_line_spacing(p_label)
    add_styled_run(p_label, "摘要：", style_body_run)

    p_abs = document.add_paragraph()
    set_single_line_spacing(p_abs)
    add_styled_run(p_abs, abstract, style_body_run)

    p_kw_label = document.add_paragraph()
    set_single_line_spacing(p_kw_label)
    add_styled_run(p_kw_label, "关键词：", style_body_run)

    p_kw = document.add_paragraph()
    set_single_line_spacing(p_kw)
    add_styled_run(p_kw, "；".join(keywords), style_body_run)

    document.add_paragraph()
